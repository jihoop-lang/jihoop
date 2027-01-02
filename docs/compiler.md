# Compiler and command line

## Driver

The [entry point](../compiler/main.jhp) matches a `Command` sum. The [driver](../compiler/driver.jhp)
loads and checks the whole translation unit before performing the
chosen action. The paths below are relative to the repository root.

| Example | Effect |
| --- | --- |
| `out/jihoop help` | Find a first command, lesson or example. `-h` opens the same short list. |
| `out/jihoop help run` | See how to run a file or a snippet. `jihoop run --help` shows the same examples. |
| `out/jihoop help JH1002` | Look up a diagnostic code. For a library name or manual page, try `jihoop help sum` or `jihoop help start`. |
| `out/jihoop --help` | Show the full reference, including proof options and target names. |
| `out/jihoop --help --ko` | Read the full reference in Korean. Both `help run --ko` and `run --help --ko` show the Korean help for `run`. |
| `out/jihoop --version` | Print the compiler version. |
| `out/jihoop lsp` | Start the [language server](#language-server) on standard input and output. |
| `out/jihoop doc` | List documentation pages in reading order. |
| `out/jihoop doc language` | Print the language guide. |
| `out/jihoop search sum types` | Find pages containing the phrase “sum types”. |
| `out/jihoop check examples/tree.jhp` | Check declarations, bodies and compile-time expressions. |
| `out/jihoop check --lib lib/std/option.jhp` | Check a library without requiring a `main` function. |
| `out/jihoop check --verified examples/manual_memory.jhp` | [Require a proof](safety.md) of every function in the file and its includes. Also available with `build`, `run` and `emit-core`. |
| `out/jihoop emit-core --static-safety examples/static_bounds.jhp` | [Require bounds at compile time](safety.md#require-bounds-at-compile-time) and inspect the array access. The same flag works with `check`, `build` and `run`. |
| `out/jihoop check examples/kernel.jhp` | Check a proof without a runtime entry point. |
| `out/jihoop check --explain examples/verified_search.jhp` | Show [symbolic proofs and failing branches](symbolic.md#understand-a-failed-proof) on standard error. |
| `out/jihoop check --faces examples/filling.jhp` | Draw [cubical face diagrams](cubical.md#inspect-a-face-system) and locate conflicts. |
| `out/jihoop check --cubical-stats tests/kernel.jhp` | Write per-declaration work and totals to standard error. |
| `out/jihoop emit-core examples/choice.jhp` | Print instructions for functions reachable from the entry point. |
| `out/jihoop build examples/hello.jhp -o out/hello` | Write a native executable. |
| `out/jihoop build -g examples/tree.jhp -o out/tree` | [Step through source lines](#debug-a-linux-executable) in a Linux debugger. |
| `out/jihoop build -g --target wasm32 examples/tree.jhp -o out/tree.wasm` | [Find the source line](#debug-a-wasi-module) for a WebAssembly instruction. |
| `out/jihoop cc examples/c/hello.c -o out/hello-c` | [Compile C](c.md) to a native executable. |
| `out/jihoop cc -E examples/c/arithmetic.c` | Print expanded C tokens after includes and macro substitution. |
| `out/jihoop translate-c examples/c/arithmetic.h -o out/arithmetic.jhp` | Generate an editable list of [header imports](c.md#import-a-c-header). |
| `out/jihoop build -c examples/c/quote.jhp -o out/quote.o` | Export public functions as a Linux ELF object. |
| `out/jihoop ar rcs out/libquote.a out/quote.o` | Create or update a [static library](c.md#build-and-link-a-static-library). |
| `out/jihoop run examples/c/shop.c -Lout -lquote` | Link that library to a C program and run it. |
| `out/jihoop run examples/hello.jhp -- world` | Run the result on this host. |
| `out/jihoop run --offline examples/packages/src/main.jhp` | Resolve a local dependency and run the project. |

To try an expression, run `eval`. It displays the last value using the
same rules as `println`. A trailing semicolon discards it. A call that
returns `()`, such as `println(42)`, needs no extra output. Use `--type`
to inspect the type without running the program, including on WASI.
By default, `eval` verifies indexing, slice bounds and integer division
before it runs any part of an expression. For example, `eval '6 / 0'`
fails during compilation, while `eval --type '6 / 0'` prints `i64`.

```sh
out/jihoop eval '6 * 7'
out/jihoop eval 'let n = 7; [n, n * n]'
out/jihoop eval --type 'fn square(n) = n * n; square(1.5)'
```

Pass one argument or use `eval -` for standard input. Separate a declaration
and the next expression with a newline or a semicolon. The examples above print `42`,
`[7, 49]` and `f64`. To run a complete program or check a proof without
creating a file, use these commands.

```sh
out/jihoop run -e 'println(6 * 7)'
out/jihoop check --goals -e 'theorem keep(b: Bool) -> Path(b, b) by refl'
out/jihoop run - < examples/learn/switch.jhp
```

In `run`, `check`, `build` and `emit-core`, replace the filename with `-e CODE`
or `-`. With `-e` the program can read standard input. With `-` the compiler
reads it through the end of the stream. The source name in diagnostics and
`argv[0]` is `<eval>` or `<stdin>`. For `build`, supply `-o` too.
If the output file name matches a standalone option for that command,
prefix it with `./`. For example, `-o --verified` stops before compilation.
Write `--verified -o app` to check proofs or `-o ./--verified` to use that
file name. Use `-o ./-I` for `-I`. Names such as `-Icustom` and `-log` work
as written. The same rule applies to proof and goal output paths in `check`.
To save both a proof and its goals, run `check` twice. Use
`--cubical-proof out/example.jcube` on the first run and
`--cubical-goals out/example.jgoals` on the second.

When redirecting a source file into `-`, keep the output separate.
The native compiler rejects the same file even under another hard link.
The WASI compiler cannot identify a redirected file. Pass its name directly
to get the same protection.

Try `jihoop check -e 'fn price(n: i64) { return n * 7 }'`.
Both `check -e` and `check -` accept a declaration or expression on
its own. A successful check prints nothing. Use `eval` to see a value.
Generic bodies are checked when you call them with concrete inputs.

These inputs run as standalone files with the installed libraries and
relative imports from the working directory. They skip project discovery
and dependency downloads.

To check unsaved changes in a project, give standard input a filename.

```sh
out/jihoop check --stdin-file examples/packages/src/main.jhp < examples/packages/src/main.jhp
```

`--stdin-file` uses that path for diagnostics, relative imports, package
resolution and the project's verification rules. The directory must exist,
but the file may be new. Use `--lib` for a module without an entry point and
`--diagnostics-json` for byte ranges and suggested edits. Each check reads
the whole draft, stays offline and leaves the source and lock file alone.
Fetch missing dependencies first. Use saved files for `--watch`,
`--incremental`, proof output or additional C inputs.

For [projects and packages](packages.md), omit the source argument to use
the entry declared in [project.jhp](project.md). The [package resolver](../compiler/pkg/resolve.jhp)
loads manifests and the project lock before reading the source. Use
`--offline` to prohibit Git downloads, or `jihoop fetch` to prepare them
in advance. The resolver runs Git by its path in `PATH`, so a Git wrapper
can locate its own files using `$0`. A project build can omit `-o` as well.

On a native host, `jihoop hello.jhp world` runs the file with a single
argument. With `run`, put `--` before the program's arguments. For example,
`jihoop run hello.jhp -- --help` passes `--help` to your program.
Put `-C DIR` before a command to start it in another directory.
If the project has a [build.jhp](tasks.md), `jihoop build` runs its
`build` function. Use `jihoop build --project` to compile the entry directly.
Use `jihoop test --list` to browse [test cases](testing.md), `jihoop ci`
to run the project's checks and `jihoop install .` to [install the command](tools.md).

`build` writes a temporary file beside the destination, then renames it
after the write succeeds. It rejects a destination that is an input file.
`run` uses the source path as the program name. Linux uses `memfd_create`
and `execveat`. [Jihoox](targets.md#x86-64-jihoox) replaces the running
program with a JX64 image held in memory. On [macOS and Windows](targets.md#macos-and-windows)
it starts a child from a temporary executable and deletes the file when
the child exits. If the host restricts this, use `build` and run the saved binary. The driver reports source and I/O
failures with status 1 and usage errors with status 2. A successful
`run` passes through the program's own status.

If you mistype a long option for `check`, `run`, `build` or `emit-core`,
the compiler suggests a spelling when it finds a single close match for
that command. For example, `jihoop check --verfiied hello.jhp` suggests
`--verified` and exits with status 2. Correct the command and run it again.

`check --lib` accepts a standalone library or the entry in a project.
It checks ordinary function bodies, constants and proofs. A declared
entry point still needs a valid signature. The checker visits every member
of a parameterized module. It checks a generic runtime function body when
specialized. Plain `check` continues to accept proof libraries without
`main`. The flag is exclusive to `check`.

Source errors start with the file, line and one-based byte column.
The compiler marks the offending token with a caret. It preserves tabs
and clips long lines at grapheme boundaries, keeping accents with their
letters and skin tones with their emoji. An invalid UTF-8 byte, a
bidirectional override or a zero-width joiner appears as `?`. The caret
uses the estimated display width of the text you see. Emoji widths can
vary across terminals. For example, running
`out/jihoop check tests/missing.jhp` reports

```text
tests/missing.jhp:4:5: error: non-exhaustive match, missing None
  |     match x {
  |     ^
```

A spelling hint points to a name you can use at that location. For example,
if you wrote `let score = 42` and then typed `scroe`, the first line ends
with `unknown name scroe. Did you mean 'score'?`. The same rule works for Unicode
names. For a renamed import, check the spelling after `as`. Only exported names are available after a
module prefix. In a `match`, the compiler looks for an unused constructor
of the matched type. If several spellings are equally close, it leaves the
choice to you.

When an import is missing, Jihoop can suggest one for common helpers.
For example, `for part in clusters("한🇰🇷") { println(part) }` gets the
suggestion `import std.grapheme { clusters }`. If you already imported
that module as `g`, the suggestion is `g.clusters`. Use
[`jihoop fix`](#preview-and-apply-fixes) to preview a checked patch.

If you update a value declared with `let`, the diagnostic tells you which
line to change to `var`. For a parameter or a value bound in a `match`
arm, make a writable copy with `var total = count`. In an `if` or `while`
condition, use `==` to compare scalar values. To test a constructor such
as `Red`, use `match`.

Try `jihoop run --en -e 'let n = 6; n += 1; println(n)'`. The compiler
marks `+=`. The hint points you back to `let`. Change it to `var` and
run again to see `7`.

Try `jihoop check -e 'println([1,2)'`. The `JH1018` error marks `)`
and a note points to the unmatched `[`. The suggested `) → ])` keeps
the closing parenthesis for `println`. If a closer is missing at the
end of the file, look for the opening character under the caret.
For example, `println(42 // comment` gets `+ 1:11 | insert )`, just
before the space and comment.

For `fn add(x, y) = x + y`, the call `40 |> add()` passes only `x`.
`JH1044` reports `expected 2, found 1` and points to `y` in the
declaration. Write `40 |> add(2)` to get `42`. Count each value and
callback once, skipping explicit type arguments. If a direct call passes
an argument of the wrong type, look for the `parameter declared here`
note, even when the function comes from another module.

A suggestion such as `+ 1:1 | let → var` gives the line and byte column
of the token to change. An import on a `+` line goes before the first
line of code, after any `#!` interpreter line. The terminal leaves your
file alone. In the playground, **Apply**
appears only if the proposed change passes a fresh check of the whole
draft. You can undo it, edit it or run it yourself. A type check cannot
tell whether a program prints the answer you meant.

Use `--ko` or `--en` with `run`, `check`, `build`, `emit-core` or `eval`
to get a short explanation after common Jihoop diagnostics. The original
English message and source location stay available. A code beside the
caret, such as `[JH1002]` for an assignment to a `let` binding, identifies
the same help topic in either language. To read it later, run
`jihoop doc JH1002` or `jihoop doc --ko JH1002`. Editors also receive
the code with the diagnostic. The prompt and
lessons use their selected language automatically. In the playground,
choose **Go to error** to select the line in your program.

## Time a check

To find out where a check spends time, run the native compiler with
`--timings`. You can still target another machine.

```sh
out/jihoop check --offline --timings compiler/main.jhp
out/jihoop check --timings --static-safety --target wasm32 examples/recovery.jhp
```

After checking, the compiler writes a table of elapsed milliseconds to
standard error. The `total` covers the reported phases from import
preparation through the last compiler pass. It excludes command-line
setup, waiting for stdin or edits, and writing proof files. The host's
monotonic clock may have coarser resolution than the nanoseconds shown.

- `sources` covers loading the input and imports. `declarations` includes
  signatures and the C front end. `lowering` constructs Core instructions.
- `contracts`, `effects` and `lifetimes` cover implementation proofs,
  call effects and memory ownership. `guard setup` and `ranges` prepare
  static safety checks. `guards` checks remaining obligations at their
  use sites. `finalize` includes any optimization and Wasm stack analysis.
- With `--incremental` or `--watch`, each completed check gets a fresh
  table. An unchanged program shows just `reuse` and `total`.

A source error keeps its usual diagnostic without a partial table.
`--diagnostics-json` still writes diagnostic records to standard output.
The WASI-hosted compiler does not support `--timings`.

## Read check diagnostics in CI

Use `jihoop check --diagnostics-json` to collect Jihoop source errors as
JSON Lines on standard output. The usual text stays on standard error.
For example, this check exits with status 1 and writes one line to the file.

```sh
jihoop check --diagnostics-json -e 'let = 0' > diagnostics.jsonl
```

```json
{"version":1,"severity":"error","path":"<eval>","line":1,"column":5,"offset":4,"length":1,"message":"expected a name"}
```

Use the exit status to decide whether the check passed. Success produces
no events. Jihoop stops at the first error. Failures before checking source
tokens, including bad options, project setup errors and files that cannot
be opened, also produce no events. The flag works for a single Jihoop
check on native hosts and WASI. It cannot be combined with `--incremental`,
`--watch` or explicit C, object or archive inputs.

In version 1, `path` names the source that contains the error, including
imports and included files. Snippets use `<eval>` or `<stdin>`. The `line`
and byte `column` start at 1. The range starts at zero-based byte `offset`
and spans `length` bytes. A zero length marks a position such as EOF.

- `message` is an optional English summary, omitted for some custom
  diagnostics and summaries longer than 4,096 bytes. Keep standard error
  for the full explanation.
- When there is a help topic, `code` identifies it and `hint` gives the
  advice in English or, with `--ko`, Korean.
- A suggested `fix` gives a separate range in the same source and a
  `replacement` string. An insertion has length zero. Review the edit and
  check again. The compiler leaves the source unchanged.
- Each entry in `notes` has its own path, range and message. It can
  point to a parameter, a previous declaration, a precondition or the operation
  that invalidated a pointer. For a generic function, up to six call
  sites can follow.

`JH1047` means the verifier reached a [symbolic limit](symbolic.md#limits)
while checking ordinary code. The proof is incomplete, even if the input
is safe. Start with the highlighted operation. When the verifier stopped
elsewhere, a note points to that expression. For example, before reading
`xs[i]`, return early if `i < 0 || i >= xs.len`. Moving unrelated branches
into a helper can also reduce the number of paths to check.

`JH1048` marks the function whose [return type](language.md#call-a-function-from-itself)
the compiler needs when it reaches the nesting limit. Declaring the
result on that function lets its caller proceed without first checking
the entire body. The compiler still checks the body against the declaration.

## Preview and apply fixes

On a native host, run `jihoop fix` with one source file to see the
compiler's suggested edits together. For example, save this as
`answer.jhp`. It needs an import, a mutable binding and a closing
parenthesis.

```jihoop
let total = sum([14, 27])
total += 1
println(total // expected 42
```

```sh
jihoop fix answer.jhp
jihoop fix --write answer.jhp
jihoop run answer.jhp
```

The first command prints a unified diff and exits with status 1. Review
the patch before using `--write`. A spelling correction can select a valid
name with a different meaning. Here the patch adds
`import std.slice { sum }`, changes `let` to `var` and inserts `)` before
the comment. The last command prints `42`.

Each suggestion comes from a fresh offline check of the draft. The command
never runs the program. It accepts `--lib`, `--verified`, `--static-safety`,
`--target`, `-O0`, `-O3` and the usual language flags. If a check fails
without a suggestion for this file, or errors remain after 16 edits,
neither mode produces a partial patch. Errors go to standard error.

| Result | Exit status |
| --- | --- |
| Already passes, or `--write` saved a checked result | 0 |
| Patch on standard output (default or `--diff`), or a failed check | 1 |
| Invalid command syntax | 2 |

Writing uses the same file checks as `fmt --write`. It requires a writable
regular file with a single link and checks the original bytes again before
replacement. A clean file keeps its original contents and timestamp.

## Understand an error during a run

Try `out/jihoop eval 'let xs = [7, 9]; let i = 2; xs[i]'`. The compiler
points to `[` and reports `(index 2). Check 0 <= i < 2`. The valid indices
are `0` and `1`. Try again with `xs[i - 1]`. Use `--en`
or `--ko` for an extra hint, or look up `jihoop doc JH1013`.

The compiler shows each value it knows. For a length supplied at run
time it can say `i < length`. For a length of zero, no index is valid.
The slice `xs[..2]` takes both elements, while `xs[..=2]` also asks for
element 2. The latter reports `last index 2, length 2` with code `JH1038`.
These details also appear in the editor and in `check --diagnostics-json`.

- For Jihoop source, `check`, `build`, `run` and `emit-core` require
  [static safety proofs](safety.md#require-bounds-at-compile-time) by
  default. A failed proof stops compilation before the program can run.
  This also applies to snippets, direct script execution and incremental
  checks. The language options `--ko` and `--en` only change the hints.
- To migrate an older project, try `jihoop check --runtime-checks`,
  then `jihoop run --runtime-checks demo.jhp`. This mode keeps machine
  traps for checks the optimizer cannot remove. Pass the flag on each
  command, including `build --project --runtime-checks` to compile a
  manifest entry directly. It also applies to imported dependencies.
- For source locations, try `jihoop run --runtime-errors --en demo.jhp`
  or `jihoop build --runtime-errors demo.jhp -o demo`. The executable
  includes checks, paths and short source excerpts. On failure it
  reports to standard error and exits with status 1.
- To see the actual index and length at runtime, try
  `jihoop eval --runtime-checks 'let xs = [7, 9]; let i = 2; xs[i]'`.
  This runs the snippet with diagnostics enabled. You cannot combine
  `--runtime-checks` and `--type`.
- Reports cover invalid indices, slice endpoints, a null pointer in
  `str` or a nonempty `slice_from`, and invalid integer division or
  remainder in local Jihoop source. The ordinary trap remains when the
  standard library helper is missing or the function has less than 16
  words of frame space left.
- Choose at most one of `--static-safety`, `--runtime-checks` and
  `--runtime-errors`. Explicit `--static-safety` also rejects C header
  imports, C, object or archive inputs, object output (`-c`), `--pcc`
  and `--core-proof`. Without the flag, a mixed build still verifies the
  Jihoop functions. Standalone Core proofs use an independent replay.
- Tests, task runners, tool installation and the editor use the default
  safety analysis. The editor checks unsaved changes. The REPL checks
  declarations before saving them and expressions before running them.

## Debug a Linux executable

To follow the recursive calls in [tree.jhp](../examples/tree.jhp), build
with `-g` and set a breakpoint in `eval`. On a Linux host with GDB, run

```sh
out/jihoop build -g examples/tree.jhp -o out/tree
gdb -ex 'break eval' -ex run -ex bt out/tree
```

GDB stops at `match *e`. The backtrace shows the call from `main`.
At the default `-O0`, `info args` lists the parameters. Run `print *e`
to see the active constructor `Mul` and its two pointers. Follow the
left child with `print *e->Mul.arg0` to see `Add`. Fields in a constructor
are numbered from `arg0`. For a slice or string `s`, use `print s.len`
and, when the length is positive, `print s.data[0]@s.len`.

To inspect the caller, enter `up` and `info locals`. The binding `product`
holds the same tree as `*e`. Return to `eval` with `down`. Try `disable 1`,
`break tree.jhp:9` and `continue`. The breakpoint stops when `Add`
matches. Use `print x->Lit.arg0` and `print y->Lit.arg0` to read 5 and 2.

Use `next` to advance a line, `continue` to reach another call and `quit`
to leave. With an address from the same executable, `addr2line -f -e out/tree ADDRESS`
prints the function, file and line.

- `build -g` and `cc -g` add ELF function symbols and DWARF 4 line
  and call frame information on Linux. [Jihoox](targets.md#x86-64-jihoox)
  stores function names and DWARF in a JX64 debug area. Reading it
  requires a tool that understands the JX64 record format.
  For the project entry use `build --project -g`. The compiler writes the
  sections itself.
- The executable records the compilation directory and source paths.
  Keep the corresponding sources available. Omit `-g` for the usual
  compact output. The option leaves instructions and load addresses unchanged.
- At `-O0`, named parameters are available after the function prologue.
  The tables describe their storage, including record fields, arrays and
  pointers. C parameters use the compiler's equivalent scalar types.
  Function pointers show addresses.
- Use `print name` to inspect a local binding after its initializer.
  This includes loop variables, match payloads and automatic C variables.
  A name in a nested block can hide an outer variable until the block ends.
  GDB can show `<optimized out>` before a value is available. Variables
  with static storage and compiler temporaries are omitted.
- `bt` can follow calls through C callback adapters and functions without a
  frame pointer. Use `set backtrace past-main on` to see the process entry.
  These stack traces also work at `-O3`. Optimized builds omit variables,
  and combined instructions, inlining and removed code can change where
  a breakpoint lands. Multiple specializations can have the same name.
- The tables cover sources compiled in this invocation. Prebuilt objects
  and archives contribute no source lines. `-c` and `--pcc` do not support `-g`.

## Debug a WASI module

Use `build -g` or `cc -g` with `--target wasm32-wasi`. Runtimes that read
the `name` section can show function names in a trap's stack trace. To
look up a file offset from that trace, find `Code start` with WABT's
`wasm-objdump -h` and pass it to LLVM's `llvm-addr2line` as `--adjust-vma`.
DWARF addresses count from the start of the Code section payload.

This example prints `42`, then finds the multiplication in
[tree.jhp](../examples/tree.jhp) using its file offset from `wasm-objdump -d`.
The lookup prints `eval` and the path ending in `tree.jhp:10`.

```sh
out/jihoop build --target wasm32-wasi -g examples/tree.jhp -o out/tree.wasm
node --no-warnings scripts/wasi.cjs out/tree.wasm
base=$(wasm-objdump -h out/tree.wasm | awk '$1=="Code" {print substr($2,7)}')
pc=$(wasm-objdump -d out/tree.wasm | awk '$NF=="i64.mul" {sub(/:$/, "", $1); print "0x" $1; exit}')
llvm-addr2line --functions=short --adjust-vma="$base" -e out/tree.wasm "$pc"
```

The DWARF 4 sections include source paths and the compilation directory.
At `-O0` they also describe parameters and locals in linear memory. Reading
their values requires a debugger that understands `DW_OP_WASM_location`.
Optimized modules omit variables. Without `-g` the compiler leaves out
all these custom sections.

## Interactive prompt

Start `jihoop repl --en` and enter these lines one at a time. Only type
what follows `jihoop>`.

```text
jihoop> fn square(n) = n * n
Saved.
jihoop> let end = 4
Saved.
jihoop> [for n in 1..end => square(n)]
[1, 4, 9]
jihoop> :type square(1.5)
f64
jihoop> square(1.5)
2.25
```

At a fresh prompt, type `p` and press **Tab** to get `print`. If you
have also defined `path`, Tab shows the alternatives. Type `squ` and
press **Tab** to complete `square`. Add `(` and press **Tab** to see the
parameters. Press Tab after
`import std.ti` to complete `time`. Finish the line with ` as clock`
and press Tab after `clock.` on the next line. Tab uses the current
block, saved declarations, public names from imports, keywords and
built-ins. It can suggest fields when the type is visible
in the source. It also completes commands and paths for `:load` and
`:save`. If several names match, it extends their common prefix or
lists the choices.

Tab also works inside an import list. Try `import std { inp` to
complete `input`. Press **Ctrl+C** to clear the line, then try
`import std.input { read_line_i` to complete `read_line_into`.

Try a Korean alias for the standard library. Enter
`import std as 표준`, then type `표준.input.read_line_i` on the next line.
Press **Tab** to complete `표준.input.read_line_into`.
Clear the line with **Ctrl+C**. Type `표준.option.So` and press **Tab**
to complete `표준.option.Some`. Type `(` and press **Tab** again to see
`Some(T)`. The prompt also completes loop variables inside a loop body
or a comprehension's filter and result.

**Left** and **Right** move by one grapheme cluster. **Backspace** erases
the cluster before the cursor. **Delete** and **Ctrl+D** erase the next
one. For example, a Hangul syllable typed as separate jamo and an emoji
like 👩‍💻 each take one keystroke to erase.

**Up** and **Down** browse the last 32 input lines and restore your
draft. To search, type any part of a line and press **Ctrl+R**. Repeat
for older matches. At the end of a line, **Right** or **Ctrl+F** accepts
the dim suggestion. **Ctrl+C** cancels the current submission. **Ctrl+D**
on an empty line leaves the prompt. Set `NO_COLOR` to disable syntax
colors. Pipes, `TERM=dumb` and terminals without raw input use plain
line input.

Try `def flip(b: Bool) = !b` and then
`theorem twice(b: Bool) -> flip(flip(b)) == b by ?`.
The checker shows the goal. Try again with `decide` in place of `?`.
Only accepted declarations stay in the session.

- `:doc sum` shows how to import and call `sum`. Try `:doc` to browse the
  standard library or `:doc JH1002` for a hint. These leave your session intact.
- `:show` prints the saved source, including imports. `:undo` removes the
  last saved submission. `:reset` clears everything. `:quit` leaves.
- `:save squares.jhp` writes the same declarations to a new file. Calls and
  their output stay out of the file. Existing files are never overwritten.
  To pick up where you left off, start `jihoop repl` in the same directory,
  enter `:load squares.jhp` and try `square(end)`.
- `:load` checks the whole file with the current declarations. It accepts
  declarations only and never runs a program. A failed check leaves the
  session intact. One `:undo` removes the entire load. The session can hold
  4096 submissions and 1 MiB of source, including line endings.
- Type paths with spaces directly, as in `:save my notes.jhp`. Both file
  commands and relative imports use the prompt's working directory.
- A single `let` is saved as a `const`. It can hold a number, a string
  literal or a fixed array. Try `let moves = ["jump", "turn", "slide"]`
  and then `[for move in moves => move.len]`. The result is `[4, 4, 5]`.
  For a runtime result or mutable state use one block such as `{ var n = 1; n += 1; n }`.
- Delimiters, raw strings and block comments can span several lines.
  Use `:begin` and `:end` to enter a whole group or `:cancel` to discard
  unfinished input. `:type EXPR` checks an expression without running it.
- The native compiler rechecks saved declarations for each submission.
  If a safety proof fails, the prompt skips the submission and keeps your
  previous declarations. Earlier calls and output are never replayed.
  Each program runs on your computer with your permissions, with a
  ten-second timeout and a 64 KiB output limit.
  Only enter or load trusted code. Prompt lines can contain up to 4096 bytes.
  Use `jihoop run` for larger programs and programs that read standard input.

### Check one submission

`jihoop repl --check` reads Jihoop source from standard input through EOF.
It checks the whole submission without running the program or saving any
state. Append `--ko` or `--en` to choose the language of diagnostic hints.

```sh
printf '%s\n' 'fn twice(x) = x + x' | jihoop repl --check
```

| Exit status | Meaning |
| --- | --- |
| 0 | Accepted declarations, including imports and functions. Empty input and comments also return 0. |
| 1 | The compiler rejected the source. Read the diagnostic on standard error. |
| 2 | Invalid command arguments. |
| 3 (`std.repl.EXPRESSION`) | A checked expression or statement, including a literal `let` statement. |

To build a prompt, `import std.repl as prompt`. Start each submission with
`var lines = zeroed(prompt.Lines)`. Call `prompt.commands(&lines)` before
recognizing a command and `prompt.scan(&lines, line)` for each source line
without its newline. Continue while `prompt.more(&lines)` is true. Skip a
submission if `prompt.has_code(&lines)` is false.

Pass the saved declarations and the left-trimmed submission to
`prompt.prepare(dst, saved, text, single)`. Set `single` to
`!prompt.compound(&lines)` for ordinary input to turn a standalone `let`
into `const`. Use `false` for groups, file loads and type queries. The
result is a byte count, or `-1` if the buffer is too small. Send
`dst[..n]` to `repl --check`. Only on status 0, append
`dst[prompt.prefix(saved)..n]` and a final newline to the session.

For Tab completion, `prompt.preview(dst, saved, pending, line)` combines
the source without changing the session. Include the newline after each
pending line. Pass the resulting text and a byte offset to
`prompt.complete_prompt(source, cursor, names, suffix, load, list)`.
This is the policy used in both `jihoop repl` and Jihoox. For example,
`print` and `println` agree on `print` even though `pub` and `pure` also
start with `p`. In a source editor use `prompt.complete` with the same
arguments to give keywords equal weight. Supply writable
`str` slots for the candidates and a loader of type `fn(str) -> str`.
For example, with suffix `"jihoox"`, a request for `std.time` tries
`@std/time.jihoox.jhp` then `@std/time.jhp`. Return `""` for missing
files and keep the loaded source alive while using the result. The
scanner follows public re-exports, resolving quoted paths relative to
the module that declared them. For instance, `std.input` publishes
`read_line_into` from `@std/internal/line.jhp`.
For `import std.`, `list("std", dst)` fills the writable `str` slots
with filenames such as `time.jhp`. Return the total count, even if some
entries did not fit, or `-1` when directory lookup is unavailable.

Insert `result.insert` at the cursor, then advance over `result.skip`
bytes already in the line. `result.names` holds the matches and
`result.hint` can show a call signature. To wrap a list of choices,
start with `var used = 0`. Before each name, print the separator from
`prompt.choice_gap(&used, name.len, columns, "\n")`. Include any directory
slash in the byte count. Use `"\r\n"` if the terminal is in raw mode.

A full candidate buffer or an import search exceeding 16 modules or
six levels can set `result.truncated`. This lexical
search never executes a program or accepts a declaration. For history,
use `zeroed(prompt.History([4096]u8))` with `prompt.remember`,
`prompt.recall` and `prompt.suggestion`.

## Practice in the terminal

Run `jihoop learn` for six steps from counting lanterns to proving that
two flips restore a switch. Type just the replacement shown by the prompt. You can
also paste a complete edited line. Press Enter on an empty line to run
the starter, including the unfinished `by ?` in the final step.

```sh
jihoop learn --list
jihoop learn --en 2
jihoop learn 2 --try 'n * n'
jihoop learn 6 --solution | jihoop check --goals -
```

Try the optional festival challenges next. Use an array to brighten
lanterns, score a dance, then handle a missing seat with `?`. In step 4,
press Enter to see why a group of six was charged 48. Fix the bill
and try the last two steps to reverse three lanterns and prove that
reversing them twice works for every possible input.

```sh
jihoop learn challenge --list
jihoop learn challenge 4
jihoop learn challenge 4 --try 'count * 7'
jihoop learn challenge 6 --solution | jihoop check --goals -
```

- `:hint` offers a clue. `:show` shows one solution. `:quit` prints the
  command to resume. The course keeps no progress files.
- `--source` and `--solution` print a complete file, ready to edit or pipe.
  `--try` checks one answer and returns status 1 if it needs more work.
- In each set, the first five steps run your code on this machine. The last one checks
  a proof. A separate compiler process handles each answer, so an error
  leaves the exercise open. Some tasks test other inputs too.
- The terminal uses Korean for a Korean locale. Set `--ko` or `--en` to
  choose. WASI supports listing lessons and printing their code. Use a
  native compiler or the web exercises for interactive practice.

To share an exercise, open [step 2](https://jihoop-lang.github.io/jihoop/?lang=en#learn/2)
or [festival challenge 4](https://jihoop-lang.github.io/jihoop/?lang=en#challenges/4)
and choose a step. Copy the address from your browser. It includes the
step number. Your edits and progress stay in your tab.

## Language server

Build the native compiler and configure an [LSP](https://microsoft.github.io/language-server-protocol/) client
to launch `jihoop lsp --stdio` for `.jhp` files. Use the absolute path to
`out/jihoop` when running from a checkout. The `--stdio` flag is optional.
The server accepts local `file:` URIs and full or incremental changes. By
default, positions count UTF-16 code units. During initialization the server
chooses the first supported entry in `general.positionEncodings`. For example,
`🌱` takes four units in `utf-8`, two in `utf-16` and one in `utf-32`.

| Editor action | LSP message |
| --- | --- |
| [Receive diagnostics](#diagnostics-and-unsaved-changes) | `textDocument/publishDiagnostics` |
| [Open an imported or included file](#open-a-source-file) | `textDocument/documentLink` |
| [Browse the document outline](#document-outline) | `textDocument/documentSymbol` |
| [Search open files for a symbol](#document-outline) | `workspace/symbol` |
| [Find a declaration](#go-to-type-definition) | `textDocument/definition` |
| [Open the type of a value](#go-to-type-definition) | `textDocument/typeDefinition` |
| [Explore callers and callees](#call-hierarchy) | `textDocument/prepareCallHierarchy` |
| [Fold code and comments](#fold-code) | `textDocument/foldingRange` |
| [Expand a selection](#expand-a-selection) | `textDocument/selectionRange` |
| [Color names by role](#semantic-highlighting) | `textDocument/semanticTokens/full` |
| [Fix an error or add an import](#quick-fixes) | `textDocument/codeAction` |
| [Check the current argument](#signature-help) | `textDocument/signatureHelp` |
| [Show inferred types inline](#inlay-hints) | `textDocument/inlayHint` |
| [Complete a name or field](#completion-in-expressions) | `textDocument/completion` |
| [Edit a regular expression](#edit-a-regular-expression) | `textDocument/completion`, `textDocument/hover` |
| [Inspect the type of a call](#generic-calls) | `textDocument/hover` |
| [Find uses of a name](#references-and-rename) | `textDocument/references` |
| [Rename a symbol](#references-and-rename) | `textDocument/rename` |
| [Format the document](#format-source) | `textDocument/formatting` |
| [Format selected lines](#format-source) | `textDocument/rangeFormatting` |

### Diagnostics and unsaved changes

Try opening `examples/modules/main.jhp` and jumping from an imported name to
its definition. Change a name without saving to see the first compiler error.
Undo the edit to clear it. Checks use unsaved buffers and the project's
existing dependencies. Run `jihoop fetch` first if dependencies are missing.
The server checks libraries without requiring `main` and retries private
`include` fragments from the project entry when needed. It follows nested
includes and the selected target file, even before you save it. If the
entry does not include the file, you see the file's own diagnostic.
For native projects embedding a `jihoop` source dependency, the server
uses that toolchain's libraries unless you set `JIHOOP_LIB` explicitly.

In editors that support diagnostic links, follow `parameter declared here`
from a missing or mistyped argument to the function signature. Other links
can take you to a previous declaration, the precondition a call failed to
meet, or the operation that invalidated a pointer. If an import fails to
check, follow the link to the error in the imported file, even when the
editor has yet to open it.

An editor can send a whole rename in one `textDocument/didChange` notification.
Each range addresses the text left by the preceding edit. For disjoint edits,
send the last one first to keep the original positions valid. If any range
splits a UTF-8 sequence or UTF-16 surrogate pair, or refers to a missing line,
the server discards the whole batch and keeps the previous document version.

If an editor sends a newer version with identical text, the server republishes
diagnostics for that version without rechecking files that import it. Saving
the document or notifying the server of file changes still triggers a check.

### Open a source file

In [the modules example](../examples/modules/main.jhp), follow `io` in
`import std.io` or `units.jhp` in the next line. The language server links
the last module name in each dotted or grouped import and the path inside
the quotes of an `import` or `include`. Each link opens the file the compiler
selected, including unsaved buffers and target-specific implementations.
An unresolved import has no link. Earlier paths that loaded successfully
remain available while you finish typing.

For example, on x86-64 Linux, opening a new `math.x86_64.jhp` buffer
redirects existing imports of `math.jhp` immediately. Close it without
saving to return to the portable implementation.

### Document outline

Open the editor's **Outline** view to browse declarations in source order.
Expand a module to see its members, a `struct` or `union` to see its fields,
or a `type` to see its constructors. For example, expand
`type Choice = Yes | No` and choose `No` to jump to its declaration.

Editors that advertise `hierarchicalDocumentSymbolSupport` receive this
tree. Other editors receive a flat list of declarations. Workspace symbol
search also returns a flat list and covers the files you have open.

### Go to type definition

In [the reader example](../examples/modules/reader.jhp), place the cursor
on `a` in `Counting.sum(&a)` and choose **Go to Type Definition**. This opens
`Counter.Cursor`. Try `b` in `Fixed.sum(&b)` to find `Repeat.Cursor`.
**Go to Definition** takes you to the variable itself.

The `textDocument/typeDefinition` request follows a binding, parameter,
field or call result to its record, union or sum type, including through
pointers and import aliases. For a generic value, the server follows the
declaration shared by the checked calls. It returns no location for
built-in types, unresolved values or calls that disagree on the declaration.

### Call hierarchy

In [the modules example](../examples/modules/main.jhp), open **Call Hierarchy**
on `main` and choose **Outgoing Calls**. Select `print_int` to see both call
sites. The two functions named `bytes` have separate entries because one
comes from `decimal.jhp` and the other from `binary.jhp`. Choose **Incoming
Calls** on either function to return to its caller.

The server follows direct calls in successfully checked open files and
their imports, including unsaved changes, aliases and pipelines. Top-level
statements appear under the file name. A generic call site appears only
when its checked specializations agree on the target. Passing a function
as a value and calling through a runtime function pointer add no entries.
Clients send `textDocument/prepareCallHierarchy` on a declaration or call,
then pass the returned item to `callHierarchy/incomingCalls` or
`callHierarchy/outgoingCalls`.

For a large hierarchy, include a string or integer `partialResultToken`
in the incoming or outgoing request. When the result has more than
4,096 call sites, the server sends ordered arrays via `$/progress` and
finishes with `null`. A single large caller or callee may span batches.
Append the `fromRanges` of consecutive entries for that same item.
Without a token, or when repeating it would exceed the message budget,
the server returns the grouped array directly. The limits of 32,768
sites and 16 MiB apply before any batch is sent.

### Fold code

Open [the reader example](../examples/modules/reader.jhp) and fold a function
to see its signature and skip the body. You can also fold multiline calls,
arrays, raw strings, block comments and runs of consecutive `//` lines or
single-line imports. Braces in comments and literal text leave the enclosing
fold intact.

The server uses the current buffer, including complete groups before an
unfinished string. It respects `lineFoldingOnly` and `rangeLimit` and returns
up to 8,192 folds in source order. In line-only editors, a line such as
`} else {` stays visible when you fold the first branch. Folding and selection
track up to 512 open delimiters at a time.

### Expand a selection

In [the reader example](../examples/modules/reader.jhp), place the cursor on
`a` in `io.print_int(Counting.sum(&a))`. Use **Expand Selection** repeatedly
to select `a`, `&a`, `(&a)`, `Counting.sum(&a)` and then the surrounding
code. The editor can also select an argument, a subscript, a block or a
checked declaration. Inside a formatted string it follows the expression
between braces.

`textDocument/selectionRange` accepts up to 1,024 positions in the current
buffer. The server returns a separate chain in request order for each
cursor, with up to 48 nested ranges ending at the whole document.

### Semantic highlighting

Enable **semantic highlighting** in the editor. In `println(f"Score {score}")`,
`score` keeps its variable color inside the string. A theme can distinguish
read-only bindings such as `let score = 42` from a mutable `var score = 42`.
It can also distinguish a parameter from a field with the same name.

If colors are missing, check `semanticTokensProvider.legend` in the
`initialize` response. The client needs to support the `relative` format
and share at least one token type with the server.

The server supports `textDocument/semanticTokens/full` and
`textDocument/semanticTokens/range` with relative positions in the negotiated
encoding. It splits multiline comments and ordinary raw strings into one
token per nonempty line. Requests use the current buffer and checked names
from its imports. If a check fails, the server still highlights complete
literals, comments, reserved words and names resolved before the error.

Editors that advertise `textDocument.semanticTokens.requests.full.delta`
can send the latest `resultId` as `previousResultId` in a
`textDocument/semanticTokens/full/delta` request. The response contains
edits to the previous integer array. For example, inserting a blank line
can change just the first token after it. Range requests leave the full
result intact. The server keeps the latest results for up to eight open
documents within an 8 MiB budget. An unknown or expired ID gets a fresh
full result.

### Quick fixes

Place the cursor on an underlined `scroe` and open **Quick Fix** in your
editor to change it to `score`. For `.jhp` files this also works on names
in proofs, `=` in scalar comparisons and writes to a `let` binding. The
last fix changes the declaration to `var`. The server offers edits in the
open file and includes its checked version for clients that support
`documentChanges`. You choose whether to apply them.

Try `println([1, 2)` and open **Quick Fix** on `)` to add the missing
`]`. In `println(42 // answer`, place the cursor on `(` or just after
`42` to insert `)` before the comment. The server checks that the
repaired file passes before offering a delimiter fix.

Try typing just `println(sum([14, 28]))`. The diagnostic suggests adding
`import std.slice { sum }` at the top. In a script starting with
`#!/usr/bin/env jihoop`, the import goes on the second line so you can
still run the script directly. If you already have `import std.slice
as numbers` it suggests `numbers.sum`. For names used in the lessons the
compiler can group nearby uses from the same module. **Quick Fix** only
offers these imports and qualifications after checking the proposed
change against the current contents of the open files.

In a proof, hover over [`?`](tactics.md#ask-for-the-next-proof-step) to
inspect the current goal. Open **Quick Fix** on the same token to see a
tactic if replacing `?` makes the whole file pass a fresh check.

### Fix All in the current file

Try **Fix all Jihoop errors** on these three lines. The editor can
offer one change that adds the import for `sum`, changes `let` to
`var` and closes the call before the comment.

```jihoop
let total = sum([14, 27])
total += 1
println(total // answer
```

The server checks each suggestion offline with the current contents of
open imports. It offers edits for the original document version only
after the whole draft passes. An error in an import or a later error
without a suggestion stops the process without offering a partial edit.
The checks have a combined limit of 16 suggestions and 15 seconds.
Review the changes, especially spelling corrections. The server never
runs the program or saves the file.

Editors that support literal code actions with a source kind and
`workspace.workspaceEdit.documentChanges` can set `context.only` to
`["source.fixAll.jihoop"]` in a `textDocument/codeAction` request.
The parent kinds `source.fixAll` and `source` also match. Automatic
and unfiltered requests keep the usual **Quick Fix** behavior.

### Signature help

Type `println(` on the first line to see signature help. Hover over `print`
or `println` to see how they separate values and handle newlines. If you
declare or import your own function, the editor shows its signature.
In `format(mem, "score", 42)`, both `"score"` and `42` highlight `values...`.
If you type `mem |> format(`, the pipe already supplies the arena.

In a file with top-level statements, completion and navigation use the
names you wrote. The generated `main` stays out of the symbol list.

### Inlay hints

Enable **Inlay Hints** in your editor to see inferred types beside names.
For example, `let scores = [20, 22]` shows `: [2]i64` after `scores`.
The hints also work on constants, mutable variables, loop variables and
parameters. They leave the file unchanged and disappear when you write
the type yourself. The server answers `textDocument/inlayHint` for the
requested range of the current buffer, including unsaved edits.

In a generic function, a hint appears only when the checked calls agree
on that binding's type. If the function lives in a library, open a file
that calls it. With both `square(6)` and `square(1.5)`, hover over each
call to see its own type.

### Completion in expressions

In `println(f"total={add(20, 22)}")`, place the cursor before `22` to see
the second parameter of `add`. Completion and signature help also work
while you are still writing the expression between braces. Literal text,
including `{{total}}`, and comments get no identifier completions.

You can ask for a local name in `println(sco` or a parameter in
`add(score, ` before typing the closing parenthesis, even with more
statements below. The server tries closing unfinished calls and subscripts
in a temporary copy for suggestions. At the same cursor position, completion
and signature help can share the result until the source or its imports
change. Diagnostics and navigation still use your original text.

Hover over `MOVES` in `const MOVES = ["turn", "slide"]` to see its
inferred type `[2]str` beside the original expression. Type `.` after
text, an array, a slice or a SIMD vector to complete `len`. Hover
over `len` in `[10, 20, 30].len` to see `len: i64 = 3`. The editor shows
the size of a fixed array or vector and the byte count of a literal.
A slice can change
length at runtime, so its hover shows `len: i64`.

Field completion follows the checked type through calls, subscripts and
nested records. If `rows[0].point` is a `Point`, type `rows[0].point.` to
see the fields of `Point` that are visible here. The same works after
`make_point().`. Choosing a completion in the middle of a field name
replaces the whole name.

In a `.jhp` file, complete `import st` to `import std`. Both `import std.inp`
and `import std { inp` offer `input` from the project's toolchain.
Inside `import std.input { `, choose a public name such as `read_line_into`.

After `import std`, type `std.io.pr` to complete `println` or `print_int`.
Comments between names and dots are allowed, as in `std. /* output */ io.pr`.
Each dot follows the [module's public names](modules.md#publish-an-interface),
including re-exports. Inside a module you can also complete private helpers
by name. A local alias from `open std { io as console }` makes `console.`
available until the end of that block.

### Edit a regular expression

Keep both backticks around a [regex pattern](regex.md) while editing it.
This example prints `42 봄`. Hover over `이름` in the pattern to see the
capture number and field type. Use **Go to Definition** to jump to the
field in `Label`.

```jihoop run
import std.arena { arena, release }
import std.regex
import std.result { Ok }

struct Label { id: u64, 이름: str }

let mem = arena()
defer release(mem)
let rule = `(?<id>\d+)-(?<이름>\p{Hangul}+)`
if let Ok(label) = regex.static_extract(Label, mem, rule, "42-봄") {
    println(label.id, label.이름)
}
```

- Type a backslash to see escapes. Request completion after `(?` to see
  group forms and flags. Inside a character class, `\b` means backspace.
  Outside it, `\b` marks an ASCII word boundary.
- Request completion after `\p{` or `\P{` to browse Unicode properties.
  Try `Script=` or `gc=` inside the braces to narrow the choices.
- In [`static_extract`](regex-static.md), request completion after `(?<`
  to see public fields that still need a capture. When renaming a field,
  update its capture in the string too.

The server recognizes calls resolved to `std.regex`, including imports
with aliases. It checks quoted and raw pattern literals, including named
constants. Syntax errors in `compile`, `prepare`, their `_nfc` variants and
`compile_with_lookaround` appear as hints because the program can handle
the error. The [static functions](regex-static.md) report compiler errors.
The server maps each position back to the source, including escapes in
double quotes. Highlighting, hover and completion inside the pattern use
raw strings. A theme can color the `regexp` tokens separately from strings.

### Generic calls

Try calling the same function with two number types.

```jihoop run
fn square(x) = x * x
println(square(6), square(1.5))
```

Hover over the first call to see `fn square(x: i64) -> i64`. The second
shows `fn square(x: f64) -> f64`. In the declaration you still see
`fn square(x)`. Hover over `x` in the body to see that its type depends
on the call. If a call inside the body has several checked signatures,
the editor can show up to eight of them together. When you work on a
generic function in a library, keep a file that calls it open too.
The editor uses those checked calls to show types and lengths, jump to
definitions and find references inside the body. Hover and signature help
also identify built-in `print`, `println` and `format` calls in the library.

Renaming `twice` updates `fn wrap(x) = twice(x)` when a caller of `wrap` is open.
If the callers resolve a field to different declarations, the server
declines a rename that would change both.

Signature help follows the same rule. As soon as you type `value |> add(`,
the editor highlights the second parameter. The pipe already supplies
the first argument. Until you finish typing, the editor may show the
written signature.
In `pick(40, [1, 2], 3)`, both array elements belong to the second
parameter. The hint stays on that parameter inside brackets and grouped
expressions, then switches to a nested function when you enter its call.

Parameter completion works before the first call. After the compiler
checks the body you can navigate and rename its parameters.

Inside a `for`, the loop variable appears after the collection or range.
In proofs, hover over a parameter to see its written type. For
`def flip(b: Bool) = !b`, hover shows the declaration up to `=`.

### References and rename

Hover shows declarations, inferred local types and proof goals at tactics.
Hover over a box or Glue operator to see its checked face diagram.
The server also provides completion, call signatures, symbols, references,
document highlights, rename and `jihoop fmt` edits. Workspace symbols cover
open documents. References also follow their imports. Open the declaration
and files you want to rename together. The server checks the proposed edit
and declines it if a known edit requires a closed file or fails to compile.
If an open caller of the library has an error, fix it before renaming.
Its partial check may have missed a reference.
If your editor supports `documentChanges`, the rename includes the checked
version of each file so the editor can detect intervening changes.
Review public API changes in other consumers separately.

The server checks which declaration each renamed use refers to. For
example, it rejects renaming `emit` to `println` if `import "log.jhp" *`
would redirect an existing `println(42)` call to that function. With
`import "log.jhp" as log`, `log.emit(1)` can become `log.println(1)`
while `println(42)` still calls the built-in.

For large result sets, an editor can send a string or integer
`partialResultToken` with `textDocument/references` or
`textDocument/documentHighlight`. The server can then send ordered arrays
of up to 1,024 entries each via `$/progress`, followed by a `null` result.
It may also return one ordinary array. Without a token it always uses a
single response. The same limits apply to both forms. A list exceeding
32,768 locations or 16 MiB is rejected before any batches are sent.

In `Point { x, y }`, go to the definition of `x` to see both the local
and the record field. Renaming `x` here to `left` renames the local and
writes `x: left`. Renaming the field at its declaration instead writes
`left: x`. The server also checks references from open files that call
a generic function.

Completion matches the exact spelling you type. You can rename `square` to
`area` across open files. The new name must be a valid identifier of up to
256 UTF-8 bytes. Both programs and [scripts](script.md) use `.jhp`.
Opening a legacy `.jhps` file gives a migration diagnostic.

### Session limits

A session holds up to 128 open documents,
16 MiB per document and 32 MiB of open text in total. Each check has a
15-second timeout. The WASI build has no stdio server.

## Format source

In an editor, **Format Document** uses the current buffer, including unsaved
changes. The language server returns edits for the whitespace that changed.
For example, formatting `let n=42` on a line ending in LF inserts a space
on each side of `=`. It leaves the surrounding lines in place. On a file
with thousands of changes the server can combine later edits into one.
A clean document returns an empty list.

**Format Selection** formats the complete lines touched by a nonempty
selection. For instance, select from the middle of line 3 to the start of
line 5 to format lines 3 and 4. The server uses the whole document to
determine indentation, so the selection can start inside a block. It
leaves other lines unchanged. An unmatched delimiter anywhere in the
buffer can prevent formatting.

```sh
jihoop fmt examples/slices.jhp
jihoop fmt --check examples/slices.jhp examples/verified_search.jhp
jihoop fmt --diff main.jhp
jihoop fmt --write main.jhp
```

`fmt` prints a single file to standard output. Use `-` for standard input.
`--check` prints each path that needs formatting and returns 1 if any differ.
Use `--diff` to preview the same changes as a unified diff with three lines
of context. It returns 1 for differences and prints nothing for clean files.
Both modes leave the input untouched and accept several files or a single `-`.
For example, `printf 'let n=42\n' | jihoop fmt --diff -` shows the spaces
that would be added around `=`. The formatter runs without an external
`diff` command, including on WASI.

On native hosts, add `--recursive` to process directories and individual
files together. Choose a mode explicitly and put both flags before the
paths. For example, run the first command in CI and preview the patch
before using the last command locally.

```sh
jihoop fmt --check --recursive src tests
jihoop fmt --diff --recursive src tests project.jhp
jihoop fmt --write --recursive src tests project.jhp
```

The formatter collects regular `.jhp` files in byte order and handles
overlapping paths once. It skips symbolic links and directories named
`.git`, `.hg`, `.svn`, `.jihoop`, `.cache`, `__pycache__`, `deps`,
`vendor`, `node_modules`, `out`, `build`, `dist` or `target`. A recursive
argument through a link or one of these directories is an error.
Omit `--recursive` for stdin or to name a file in an excluded directory.

Use `--write` on native hosts to replace changed files one by one.
If a later file fails to format, earlier replacements remain in place.
Each destination must be a writable regular file with a single link.
The formatter refuses symbolic links. Linux and macOS preserve the Unix
access bits and reject special mode bits. Windows rejects read-only files
and reparse points. The replacement has a new file identity. Use the
standard output mode if you need to preserve extra file metadata.

The [formatter](../compiler/format.jhp) uses four spaces per nesting
level, adjusts operator spacing, trims trailing spaces on line comments
and leaves at most one blank line between statements. It preserves literal
spellings, nested block comments and the line breaks separating tokens.
In a CRLF script, `fmt` ends the `#!/usr/bin/env jihoop` line with LF
so Unix can find the interpreter. It keeps CRLF inside raw strings.
It indents contract clauses separately from fields such as `invariant: *Expr`
and keeps pointer array types together in `zeroed([8]*i64)`.
Local `ghost` templates and values in a `verified fn` align with
`requires`. Shared predicates stay at declaration level.
The formatter keeps `owns(p) ** reads(q)` together. It separates
multiplication from dereferencing in both `x * *p` and `x /* scale */ * *p`.
In proof blocks it keeps the reverse rewrite arrow together in
`rw <- h` and `simp only [<- h]`.
It checks delimiters and lexes the result again before writing. Run
`jihoop check` separately for parsing, type checking and verification.
Formatting an individual file does not load its imports or fetch packages.

## Check sessions

On Linux, `--watch` checks once and listens for changes to sources,
target-specific siblings, manifests and lock files. Save a change to
see the next result. Stop the session with Ctrl+C.

```sh
out/jihoop check --watch --offline examples/modules/switch.jhp
```

For a tool that controls the timing, `--incremental` checks once and
checks again for each newline on standard input. EOF ends the session.
This example checks the same proof twice.

```sh
printf '\n' | out/jihoop check --incremental --cubical-stats examples/modules/switch.jhp
```

The [session](../compiler/incremental.jhp) reports module counts on
standard error. It resolves dependencies again and compares source bytes,
included fragments and the selected imports. If the entire program is
unchanged, the checker can return the previous result directly. An edit
invalidates the changed module and its importers. Other modules can reuse
signatures, types and checked proofs. On a changed program, the checker
rebuilds modules binding `main` or `_start` and lowers runtime functions
again. Work limits and statistics apply to each check's new work.

Two imports can reach the same file through hard links. If a new import
through a directory listed in `verified()` adds proof requirements to a
cached module, the checker reloads the graph without reusing prior results.

The cache lives in memory for this process only. To bound retained
history, the checker starts fresh after retaining another 128 MiB of
changed inputs and their results.
On Linux, an error discards the failed worker and the next request
starts cleanly. On macOS, Windows and WASI, `--incremental` ends at the first error.
Use plain `check` for a fresh verification of the entire graph.

## Cubical work limits

`check`, `build`, `run` and `emit-core` accept the following options.
Normal output still goes to standard output. Pass options to `run` before
the `--` that separates program arguments.

| Option | Default | Effect |
| --- | --- | --- |
| `--cubical-stats` | off | Print a row on completion of each declaration or lowering step and a summary after lowering. |
| `--cubical-budget N` | 4000000 | Limit work per definition, theorem, opaque declaration, type header, constructor, module, member specialization, function verification or runtime lowering. |
| `--cubical-total N` | 16000000 | Limit combined work across the translation unit, including imports and lowering. |

Limits take a positive decimal integer up to 9223372036854775807.
A dependency gets its own allowance. The caller resumes with its remaining
allowance, and the total charges both exactly once. Drafting and replaying
a proof share the declaration's allowance. When a limit runs out the error
names the phase, declaration and option that stopped the check.

```sh
out/jihoop check --cubical-stats examples/modules/switch.jhp
out/jihoop check --cubical-budget 6000000 --cubical-total 24000000 tests/kernel.jhp
```

Each row gives the phase, name, counters and source location. Work
counts kernel operations such as allocating terms, substituting and
comparing normal forms. Counts can change with compiler versions and
import order.

In the [switch example](../examples/modules/switch.jhp), the `theorem`
row for `Switch::initial` checks the general proof. A `specialize`
row for `Signal::initial` accounts for substituting the arguments of
that instance. A repeated check of an unchanged program can have zero
work and zero new nodes.

| Counter | Meaning |
| --- | --- |
| `work` | Units charged to this declaration or phase. |
| `nodes` | Terms created. The total includes the two initial interval endpoints. |
| `equality_hits` | Successful comparisons reused from the cache. |
| `substitution_hits` | Substitutions reused from the cache. |
| `replayed` | Independently checked outer proof scripts. Nested steps belong to the enclosing proof. |

The final row sums the counters. A program without logical declarations or verified functions
uses no kernel and reports zeros.

## Terminal documentation

Run `jihoop doc` to see the short names from the
[documentation index](README.md). Pass a name, a Markdown filename or
a quoted title from the list. These commands print the same page.

```sh
jihoop doc tactics
jihoop doc tactics.md
jihoop doc "Proof tactics"
```

The [reader](../compiler/docs.jhp) writes the original Markdown to standard
output. For long pages, try `jihoop doc language | less`. Use
`jihoop doc README` to see the full index and the examples table.

Try `jihoop doc sum` when you know the function you want to use.
It shows the import, an example, the signature and its source location.
The local compiler reads public names and comments from the installed
[standard library](api.md). You can look up a signature even if an unrelated
function body has a type error. Use `jihoop check` to validate the code.
The examples are plain text. Copy the ones you want into a program.

```sh
jihoop doc std
jihoop doc std.slice
jihoop doc std.slice.get
```

These commands list the portable modules exported by `std`, show a module's
public names and inspect one declaration. If a name like `get` belongs to
several modules, `jihoop doc get` lists the choices. Manual pages take
priority. Use `jihoop doc println` for built-in output and
`jihoop doc std.io.println` for the function that takes a single string.
Try `jihoop doc --ko println` for a Korean explanation with the same
example. This also works for `print`, `format` and `.len` (or `len`).
In `jihoop repl --ko`, type `:doc .len` to see what `.len` counts.

Lookups ignore the current project. Use `JIHOOP_LIB` to choose another
installation, or preopen a directory containing `lib/` on WASI.
`--ko` keeps the source comments and signatures in the original language.

For a typo such as `jihoop doc std.number.checked_dvi`, the compiler
suggests `jihoop doc std.number.checked_div` on standard error and returns
status 1. Both `doc` and `help` suggest a command only when a single
public path matches the correction.

`jihoop search sum types` searches for one literal phrase, including
across line wraps. ASCII letters match either case. Symbols such as
`|>` and compiler options such as `-O3` work too. Each matching page
appears once with a command to open it. Matches in headings take priority
over body text. A matching line includes its line number. An unknown page
or an empty result returns status 1. A missing search term returns 2.

Page titles in `jihoop doc` and phrases in `jihoop search` match
canonically equivalent Unicode text. For example, `café` finds the same
lines whether you type `é` as one character or as `e` followed by a
combining acute accent. You can paste a title or phrase with nonbreaking
or ideographic spaces. For example, `jihoop search --ko '커널　문법'`
matches `커널 문법`. The output keeps the spelling used in the manual.

Both commands work offline, including on first use. They read local files
and never download or cache pages. On Linux, the [installer](https://jihoop-lang.github.io/jihoop/#install)
provides the manual, compiler, standard library and [jproof](pcc.md).
Rerun it to update them together. It preserves any unrelated `jproof`
command and prints the path of the bundled checker in that case.

By default, the reader finds `../docs/` relative to the executable in
`bin/` or `out/`, even through a symbolic link. Set `JIHOOP_DOCS` to use
a different directory containing `README.md` and its linked pages. An
unreadable index produces an error with its path. A missing page leaves
the table of contents and other pages available.

With `--ko`, both commands read the `ko/` subdirectory unless `JIHOOP_DOCS`
already ends in `ko`. Search results include `--ko` in the command to open
each page. To search for the flag itself, use `jihoop search -- --ko`.

On WASI, preopen a directory containing `docs/` with
`node scripts/wasi.cjs --dir . out/jihoop.wasm doc language`.
The WASI reader uses only those local files.

## From a source file to an executable

### 1. Tokenize the source

[lex.jhp](../compiler/lex.jhp) reads byte strings and tokenizes each
source. Tokens keep their source positions. Names and punctuation
of up to seven bytes share storage with the numeric field of the
token. The eighth byte leaves room for the zero terminator.

The scanner handles ASCII directly. For other name characters,
[identifier.jhp](../compiler/identifier.jhp) decodes a UTF-8 scalar and
searches a [Unicode 18 table](../compiler/xid_data.jhp) shared with the
language server. The build uses the checked-in tables. Names retain
their source bytes. Diagnostic columns count bytes even when a character
takes two cells in the terminal. C tokens, assembly registers and package
aliases keep their ASCII spelling rules.

To verify the tables, extract the official
[Unicode 18.0.0 UCD.zip](https://www.unicode.org/Public/18.0.0/ucd/UCD.zip)
into `out/ucd`, preserving subdirectories. The archive's SHA-256 is
`7b3e555514060b92290d154f53655c5eb0fa62b16eb04c03434ff72d1a66a0d8`.
Use the [Unicode License v3 notice](../scripts/unicode-license.txt)
for this release. Its copyright year is part of the generated bytes.

```sh
jihoop scripts/unicode.jhp out/ucd scripts/unicode-license.txt --check
```

The [generator](../scripts/unicode.jhp) reads `UnicodeData.txt`,
`DerivedCoreProperties.txt`, `SpecialCasing.txt`, `CaseFolding.txt`,
`DerivedNormalizationProps.txt`, `auxiliary/GraphemeBreakProperty.txt`
and `emoji/emoji-data.txt`. The [regex tables](../scripts/regex_unicode.jhp)
also use `PropertyAliases.txt`, `PropertyValueAliases.txt`, `PropList.txt`,
`Scripts.txt`, `ScriptExtensions.txt`, `CompositionExclusions.txt`,
`Unikemet.txt`, `extracted/DerivedGeneralCategory.txt` and
`extracted/DerivedBinaryProperties.txt`.

With `--check` the generator compares all tables byte for byte, checks
regex properties and simple folds, and verifies NFC, NFD and original
grapheme spans against all five columns of `NormalizationTest.txt`.
It compares ordinary, streaming and lookaround searches for `\X` against
`auxiliary/GraphemeBreakTest.txt`. Omit `--check` to regenerate the
identifier and [standard library tables](api.md). Each set carries the
Unicode notice.

[modules.jhp](../compiler/modules.jhp) builds the import graph. Each
module owns a token stream and a table of names. An `include` joins a
private fragment to the current stream. An `import` points to a separate
module and binds its selected exports or a module alias. Re-exports keep
the original declaration identity.

### 2. Read declarations and check proofs

[decl.jhp](../compiler/decl.jhp) processes dependencies before their
clients. It collects local declarations before reading signatures, then
computes data layout. [model.jhp](../compiler/model.jhp) defines the
shared types, scopes and symbol tables.

[namespaces.jhp](../compiler/namespaces.jhp) collects inline modules and
their exported members. [signatures.jhp](../compiler/signatures.jhp)
binds type members to the implementation's public types, substitutes
them into the required function types and compares the results with
the actual declarations. Each parameter exposes just the selected names.
[module_templates.jhp](../compiler/module_templates.jhp) gives each
application a fresh token stream for resolving names. Lookup follows
the template's lexical scope. Diagnostics distinguish instances by the
file that applied the template. Core contains ordinary functions and calls.

The [proof module checker](../compiler/cubical/modules.jhp)
checks the parameter types in order and shares that context across the
body. Applying a module substitutes checked arguments into member types
and values. An opaque member keeps a neutral head applied to the
parameters, so distinct arguments remain distinguishable.

[Cubical declarations](cubical.md) keep their own syntax trees.
[definition.jhp](../compiler/cubical/definition.jhp) checks the complete
dependency graph, including unused declarations. A proof that refers to a
verified function requests its Core body and certificate on demand. For an `opaque`
declaration the checker first checks the body against its type,
then gives later references a neutral value identified by the global
symbol and its universe arguments. The normalizer can still use the
type to reduce path endpoints.

[Universe parameters](../compiler/cubical/levels.jhp) are fresh for
each declaration. A sort stores a numeric lower bound and one offset
per variable in increasing ID order. Taking a maximum merges lists,
keeping the larger offset for each variable. Substitution shifts and
merges the replacement so ordinary conversion compares canonical
forms. [Argument inference](../compiler/cubical/apply.jhp) checks
candidate levels against the instantiated signature.

[Proof tactics](../compiler/cubical/tactic.jhp) elaborate a script into
syntax, giving each branch of a split its own cursor. [Proof replay](../compiler/cubical/proof.jhp)
starts from the original assumptions and checks the resulting syntax
against the original goal. Path proofs expand to checked abstractions
and composition boxes. [Rewriting](../compiler/cubical/rewrite.jhp)
constructs a transport whose family and argument are checked again.

[Normal forms](../compiler/cubical/term.jhp) share sparse 64-bit blocks
of free variables. Each block also stores the bitwise union of its own
bits and the remaining blocks. A missing bit lets substitution skip a
subgraph immediately. A set bit still requires the exact block, since
IDs 64 apart use the same bit. A binder removes its ID from the body
before the checker adds the other children. A block lookup reuses the
oldest block directly and caches all 64 membership results for each
shared suffix it visits. Unions and removals require the exact lists
and the same variable ID for a removal.

Applications check each operand against the domain obtained from the
earlier arguments. The kernel can substitute up to eight arguments at
once into the remaining body. It keeps the type and value binders
separate because eta contraction can change the value's shape.
Substituting into the body never rewrites the supplied arguments.
At a total face or known case branch, the checker can skip unreachable
subterms. All branches and their boundaries were checked at definition time.

When applications rebuild the same dependent type, constructor spine,
face system or composition box, the checker can reuse the node and its
cached substitutions.
Sharing requires the same operation, binder, operands and global symbol.
Composition reuses the family's dimension if it is free in neither the
base nor the sides. The [filler](../compiler/cubical/compose.jhp) can
also reuse an auxiliary dimension absent from all its inputs. It creates
a fresh one if every candidate occurs. For a fixed face, substitution
restricts the incoming argument before applying a side function. This
avoids expanding a large filler only to discard it at an endpoint.

[Conversion](../compiler/cubical/alpha.jhp) pairs
binders and checks that bound occurrences refer to the same pair.
Renaming dimensions can reorder a system, so each face is matched
once together with its body. A cached comparison under binders requires
the same two nodes and the same active correspondence. If this comparison
is inconclusive, the checker substitutes a common name and can report the
path to the first differing subterm. Each kernel has bounded tables.
A collision only evicts an entry. In particular, inspecting a proof goal
cannot populate the checker's cache of induction results.

[Universe composition](../compiler/cubical/universe.jhp) keeps the
side families of a box so transport can project to the base and
recover the prescribed faces after substitution.

[Higher inductive declarations](../compiler/cubical/higher.jhp)
register type formers and check constructors in dependency order.
A recursive path field stores its instantiated path type on the
field spine. The [eliminator](../compiler/cubical/eliminate.jhp) maps
the path pointwise under a fresh dimension. Transport uses path
composition to respect the already moved endpoints.

[Nested induction](../compiler/cubical/nested.jhp) checks each
container parameter and assigns a separate set of methods to each
application containing a recursive type.
[Inductive indices](../compiler/cubical/inductive.jhp) can use earlier
families. Their images are computed from hypotheses and previously
checked methods when instantiating a dependent motive.

The [motive checker](../compiler/cubical/motive.jhp) assigns a result
family to each member of a mutual block. The
[pattern checker](../compiler/cubical/pattern.jhp) compares methods
on both faces of every dimension.
[Index coercions](../compiler/cubical/index.jhp) carry the line of
indices through transport and elimination.

### 3. Lower expressions

[expr.jhp](../compiler/expr.jhp) and [control.jhp](../compiler/control.jhp)
check and lower expressions, patterns, statements and blocks.
[generic.jhp](../compiler/generic.jhp) interns applications by family
and ordered type arguments. A function instance also records each
callback declaration in argument order. Recursive references with the
same types and callbacks share the instance.
A partial sum type can guide a constructor while checking an argument.
The compiler fills missing parameters from the callbacks and result
after inferring the payload, then interns the complete type.
[cubical/lower.jhp](../compiler/cubical/lower.jhp) emits ordinary Core
instructions for [executable definitions](cubical.md#scope-and-trust).
Calls inside a verified body expose their operations to its verifier.
[Dependent results](kernel.md#use-a-proof-in-a-program) keep proofs in
the kernel and pass the value through the ordinary calling convention.

[Verification](../compiler/cubical/verify.jhp) also runs before optimization
for every remaining `verified fn`. The [contract checker](../compiler/cubical/contract.jhp)
builds a pointwise goal. The [certificate generator](../compiler/cubical/certificate.jhp)
turns the Core results into checked matches and runs `decide` with proof replay.
Use `--cubical-stats` to see the `verify` phase and its `replayed` count.

### 4. Evaluate constants

[core.jhp](../compiler/core.jhp) defines the instructions and finds the
functions still reachable after constant evaluation. [eval.jhp](../compiler/eval.jhp)
executes these instructions in a bounded interpreter for `const` and
`comptime`. Both paths share argument layout and control flow.
Whole-word fields use slot copies. Smaller fields and indexed elements
use byte offsets into the interpreter frame. A `bounds` instruction
checks a dynamic index before computing its offset. After constant
evaluation these accesses become exact-size loads and stores.

[Decimal conversion](../compiler/precision.jhp) and the
[float evaluator](../compiler/float.jhp) share integer operations with
[the standard library](../lib/std/internal/binary.jhp). They round
directly to binary32 or binary64, including subnormal results. Constant
SIMD operations evaluate each lane at its declared width. A runtime
function address or indirect call cannot enter a constant value.

### 5. Optimize Core

With `-O3`, the [Core optimizer](optimization.md) rewrites reachable
functions, analyzes loops and recomputes reachability. It reuses a
[scratch arena](../lib/std/arena.jhp) for slot analysis. Resetting the
arena releases extra blocks and zeroes the used part of the first
block. Each backend uses a separate arena for the build and resets
it between functions.

### 6. Emit machine code or WebAssembly

[native.jhp](../compiler/native.jhp) selects x86-64 instructions.
The [integer encoder](../compiler/tinyasm/encoder.jhp),
[scalar floating-point encoder](../compiler/tinyasm/float.jhp) and
[SIMD encoder](../compiler/tinyasm/simd.jhp) emit tinyasm instructions. The [assembler](../compiler/tinyasm/assembler.jhp) patches
relative calls and branches. The [image layout](../compiler/tinyasm/image.jhp)
assigns addresses for both direct builds and static links. The
[ELF writer](../compiler/tinyasm/elf.jhp) emits Linux executables and the
[JX64 writer](../compiler/tinyasm/jx.jhp) emits Jihoox programs.
For macOS and Windows the
[image writer](../compiler/tinyasm/desktop.jhp) resolves local references,
builds system import tables and records absolute pointers for rebasing.
[Mach-O](../compiler/tinyasm/macho.jhp) and [PE32+](../compiler/tinyasm/pe.jhp)
use the same instruction encoders as their corresponding Linux targets.
For [x86-64 UEFI](targets.md#x86-64-uefi), the PE writer omits system
imports and points the loader at the x64 callback adapter for `efi_main`.

On Linux and Jihoox, [entry selection](../compiler/entry.jhp) prefers a user-defined
`_start`. Otherwise it adds [libjihoop's startup function](../lib/libjihoop/crt.jhp)
for the signature of `main`. The ordinary parser, type checker and optimizer
process this source alongside the application. [Inline assembly](../compiler/asm.jhp)
becomes one effectful Core instruction with a range of input slots and an
optional result. The [instruction encoder](../compiler/tinyasm/inline.jhp)
checks register operands and emits target bytes. The backend places the
inputs in their registers and copies out the selected result.

[arm.jhp](../compiler/arm.jhp) shares the ELF writer and supplies the
AArch64 backend. [The Wasm emitter](../compiler/wasm/) consumes the
same instructions. See [targets and cross-compilation](targets.md).

## Inspect a lowering

Run `out/jihoop emit-core examples/choice.jhp`. The source expression
`comptime score(Some(39))` has become one instruction in `main`, shown
here with the current slot numbering.

```text
%1 = const 40
```

The runtime value `extra` still depends on `argc`. Its tag and payload
occupy two consecutive words. The remaining call reads both.

```text
%14 = call score %12 2
```

A slot is a virtual 64-bit word. At both optimization levels a temporary
can live in a native register, a Wasm local or a compact frame position.
A call names its callee,
the first argument slot and the number of argument words. `copy` and
`return` also count words. `load` and `store` count bytes. An `unless`
jumps to a label when its condition is zero. Pattern matching uses
ordinary tests and branches. A type argument or callback name in square
brackets identifies a specialization and consumes no argument slots.

Core `function` takes a typed function address. `invoke` reads the address
and a contiguous set of argument words. The [call layout](../compiler/foreign.jhp)
tracks each argument's register class and stack position. The
[native adapters](../compiler/tinyasm/indirect.jhp) also use it in reverse
for C callbacks. `float` and `simd` identify their source type and operation
in the dump. Try `jihoop emit-core examples/samples.jhp`.

## Native representation

- A record uses natural field alignment. A sum starts with a 64-bit tag
  followed by its largest payload. Payload fields occupy whole words.
- Array elements follow in memory order. A union's fields share offset
  zero. Scalars travel in one word, with signed integers sign-extended.
  A SIMD value uses two words. [C calls](targets.md#calling-c-on-linux)
  use the platform ABI for each declared scalar type.
- On x86-64 the first six argument words use the System V integer argument
  registers. Remaining words go on the stack. Calls keep 16-byte stack
  alignment. Results of up to two words use RAX and RDX. Larger results
  use a caller-supplied destination passed in R10. This is an internal ABI.
- Linux output is a fixed-address ELF64 executable at `0x400000`. Headers
  and literals are read-only. Programs with C globals or block statics put
  writable data on separate pages. Code is read-execute and the stack is
  non-executable. [`_start`](targets.md#linux-process-entry)
  begins the executable segment. It receives the initial stack pointer
  on request and has no caller to return to.
- [Jihoox](targets.md#x86-64-jihoox) uses JX64. The loader maps writable
  data, literals and code on distinct pages starting at `0x400000`.
  The entry adapter reads a `Launch` record from the stack. It can pass
  the arguments directly to `main(args: []str)` or construct C-style
  arguments for a program using `argc` and `argv`.
- On Linux, reachable loader operations add the glibc interpreter, a relocation table
  and a loader page protected by GNU RELRO. Other programs stay static.

The integer encoders, branch fixups and ELF writer in [tinyasm](../compiler/tinyasm/)
are adapted from tinyasm revision `9cb46cd` (Apache-2.0).

## Current limits

The compiler accepts up to 16 MiB per source file and 48 nested imports or includes.
Type arguments can nest 64 levels deep. An expanded type application
name is limited to 1 MiB.
Expression depth is limited to 128 and a function's virtual slots occupy
at most 1 MiB. Native recursion also depends on the process stack.
Default builds keep frame locations for parameters and named locals.
Use [`-O3`](optimization.md) to enable Core optimizations such as
inlining and loop transformations. See [the language guide](language.md)
for the compile-time resource budget and pointer rules.
