# Scripts, builds and CI

On Linux, macOS or Windows, start with the Jihoop compiler and its
standard library. Create a project and run the same checks locally that
you want a CI worker to run.

```sh
jihoop init hello
jihoop -C hello build --list
jihoop -C hello test --list
jihoop -C hello ci --offline
```

The last command checks the entry, runs the greeting test at `-O0` and
`-O3`, then builds `hello` under `out/`. The project has five editable
files and a `.gitignore`.

| File | Purpose |
| --- | --- |
| [project.jhp](project.md) | Declare the name, version, entry, dependencies and runtime files |
| `src/main.jhp` | Run the application with `jihoop run` |
| `build.jhp` | Choose what `jihoop build` produces |
| [tests/main.jhp](testing.md) | Register test groups and write test cases |
| `ci.jhp` | Choose the checks for `jihoop ci` |

When you initialize an existing directory Jihoop preserves your files.
It adds the example tasks and test only when creating a new entry with
no existing build, CI or test files.

## Run a script

Save this as `greet.jhp`. The first line is optional. Jihoop recognizes
`#!` only at the very start of a file and counts it as line one.

```text
#!/usr/bin/env jihoop
import std.arena { release }
import std.task { context }

fn main(argc: i64, argv: **u8) {
    let ctx = context(argc, argv)
    defer release(ctx.mem)
    for name in ctx.args { println(f"Hello, {name}!") }
}
```

```sh
jihoop greet.jhp "Ada Lee" "Lin"
jihoop -e 'println(6 * 7)'
printf 'println(42)\n' | jihoop -
```

The script prints one greeting per argument. All words after the file
name are literal arguments, including `--help` and `--`. On Unix you can
also use `chmod +x greet.jhp` and `./greet.jhp Ada`. With the shebang you
can omit the extension and run an explicit path such as `./greet Ada`. Use
`jihoop run --offline greet.jhp -- Ada` for compiler options. Snippets
from `-e`, `-c` or `-` skip project discovery. Standalone statements like
`println(42)` need no `main` function.

Calling `context(argc, argv)` creates an arena that holds the context,
its argument list and temporary allocations. The script owns this arena.
`defer release(ctx.mem)` releases it when `main` returns, including an
early return. Keep the context and its data within that lifetime.

## Add a build target

In `hello`, replace `build.jhp` with the following module. The public
functions are targets. Private functions can share code between them.

For build targets, CI jobs and tests, Jihoop generates the caller. It
creates the context and releases its arena after your function returns.
Use the supplied `ctx.mem` for temporary storage and leave its cleanup
to that caller.

```text
import std.build { Context, program, project }
import "project.jhp" as config

// Build the default executable.
pub fn build(ctx: *Context) {
    project(ctx)
}

// Compile a second copy and print its final path.
pub fn preview(ctx: *Context) {
    let file = program(ctx, config.project().entry, "out/preview")
    println(file)
}

// Print one line for each argument.
pub fn show(ctx: *Context) {
    for word in ctx.args { println(word) }
}
```

```sh
jihoop build
jihoop build preview --target wasm32 -O3
jihoop build show -- "two words" --help
jihoop check --lib build.jhp
```

The preview prints `out/preview.wasm`. `program` appends the target's
extension and creates parent directories. `executable(ctx, source, path)`
uses an exact output name. `project(ctx)` calls `jihoop build --project`
to compile the declared entry without calling `build.jhp` again.
`stage(ctx, "out/dist")` prepares an optimized
[distribution directory](tools.md) with runtime files.

With no build file, `jihoop build` compiles the project entry. The single
target shown by `jihoop build --list` also works by name. For example,
`jihoop build build --target wasm32` compiles the same entry to WebAssembly.
An explicit source, `-o` or low-level compiler options also select the
compiler directly. `run`, `check`, `stage` and `install` skip the build file.

## Define CI jobs

`ci.jhp` can call the same functions you use locally. Add a quick check
to the default job or select it on its own with `jihoop ci quick`.

```text
import std.ci { Context, check, test, build }

// Check only the project entry.
pub fn quick(ctx: *Context) {
    check(ctx)
}

// Check the project and run the tests at both optimization levels.
pub fn ci(ctx: *Context) {
    quick(ctx)
    for opt in ["-O0", "-O3"] { test(ctx, opt) }
    build(ctx)
}
```

After checking out a trusted project and installing Jihoop, a CI worker
can run [`jihoop fetch --locked`](packages.md#check-a-lock-in-ci) followed
by `jihoop ci --offline`. Commit `jihoop.lock` so each worker fetches the
same revisions. A project with only local dependencies can go straight
to the second command. The
[package example](../examples/packages/ci.jhp) works this way.

Both commands `jihoop build NAME` and `jihoop ci NAME` accept `-O0`,
`-O3`, `--target ARCH`, `--offline` and `-- ARG ...`. Jobs run on the
host in the nearest project root, or in the current directory without
a manifest. A cross target affects the program being built. Tests still
run on the host. Each job takes either no argument or one `*Context`.
Returning normally, `true` or `0` succeeds. `false` and nonzero integers
fail. Codes 1 through 255 pass through to the caller.

Use `jihoop build --list` or `jihoop ci --list` to inspect the public
functions and their preceding line comments. Listing reads declarations
without resolving dependencies or executing jobs. A typo such as
`jihoop ci qucik` can suggest `quick` without running it. Running a job gives it
the permissions of your account. `--offline` stops the package resolver
from downloading dependencies. Nested Jihoop commands inherit this setting
through `JIHOOP_OFFLINE=1`. The job can still run other programs and access
the network.

## Make native release packages

For a tagged application, declare the supported targets in `ci.jhp`.
Use [std.release](../lib/std/release.jhp) in a job named `release` and
pass the package declared in [project.jhp](project.md).

```text
import "project.jhp" { project }
import std.ci { Context }
import std.release { packages }

pub fn release(ctx: *Context) {
    packages(ctx, project(), ["x86_64-linux", "aarch64-linux"])
}
```

Keep both Linux targets. Add `aarch64-macos`, `x86_64-windows` or `x86_64-jihoox` to
the array when the application supports those hosts. Check the module
without assembling a release with `jihoop check --lib ci.jhp`.

On a Linux CI worker with Git, GNU tar, gzip and `sha256sum`, check out the
tag and fetch the locked dependencies first. Pass the tag name and the
full lowercase commit ID from the release event as separate arguments.

```sh
jihoop ci release --offline -- "$TAG" "$COMMIT"
```

For version `1.2.3` the tag must be `v1.2.3`. Both the tag and `HEAD`
must resolve to the supplied commit. Changes to tracked files and
untracked lock files stop the job.

The job uses [jihoop stage](tools.md) to build each executable with its
declared resources. Reserve `package.json` at the root of each package
for the name, version, entry, target and commit. The job compares each
unpacked tree with the staged files, checks the native image and verifies
the SHA-256 checksum. On success it replaces `out/release` with
`NAME-COMMIT-TARGET.tar.gz` and the matching `.tar.gz.sha256` file for
each target. A failed build or check leaves the previous directory in
place. Upload the files in a separate step after the command succeeds.

To run an application-specific check, use `checked_packages` with a fourth
argument of type `fn(*Context, str)`. The callback receives the path to
the unpacked host executable. Keep additional jobs inside
`if checked_packages(...) { ... }` so they run once after publication.
The helper invokes the `release` job again in a separate staging process.

## Run commands and inspect results

[std.task](../lib/std/task.jhp) supplies the following helpers through
both `std.build` and `std.ci`. Pass an array of strings with one element
per argument. The command receives those exact arguments without shell
expansion.

| Call | Result |
| --- | --- |
| `jihoop(ctx, ["check", "--offline"])` | Run the current compiler, even when it is absent from `PATH` |
| `arguments(ctx, ["run", "main.jhp", "--"], ctx.args)` | Append each caller argument, preserving empty strings and whitespace |
| `run(ctx, ["git", "status"])` | Share the terminal and stop on failure |
| `status(ctx, words)` | Inspect the exit code |
| `capture(ctx, words)` | Return stdout, forward stderr and stop on failure |
| `output(ctx, words)` | Return `code`, `stdout` and `stderr`, with empty input |
| `feed(ctx, words, input)` | Supply input and return the same three fields |
| `getenv(ctx, key)`, `set_env(ctx, key, value)` | Read or change the environment for later child processes |
| `cd(ctx, dir)` | Change the working directory for the job and its children, retaining the original `ctx.root` |
| `write(ctx, name, data)`, `read(ctx, name)` | Create a new file or read a regular file, preserving embedded zeros |
| `replace_file(ctx, name, data)` | Create or replace a regular file for private use (Unix mode `0600`) |
| `try_replace_file(ctx, name, data)` | Atomically create or replace a private file (Unix mode `0600`), returning `false` on failure |
| `publish_file(ctx, name, data)` | Create or replace a regular file for publication (Unix mode `0644`) |

All three replacement functions reject symbolic links at the destination.
To replace an existing file, they finish writing a separate file in the
same directory before renaming it. The temporary name is independent of
the destination name, so even a maximum-length filename can be reused.
On Unix the process umask can restrict the requested permissions. On
Windows the new file inherits directory permissions.

`ctx.compiler` names the running compiler. `ctx.root`, `ctx.args`,
`ctx.target`, `ctx.opt` and `ctx.offline` describe the invocation.
Use `ctx.mem` for allocations. `ctx.timeout_ms` defaults to zero for
no deadline. A positive value limits each command and a timeout exits
with status 124. A launch failure exits with status 1. Captured streams
and file reads have a 16 MiB limit each.

## Replace generated outputs after a successful build

Use `std.build.publish` to keep a working preview available while you
generate its replacement. For example, add a target to `build.jhp`.

```text
import std.build { Context, publish }

pub fn site(ctx: *Context) {
    publish(ctx, "out/site", ["dist", "index.txt"], [ctx.compiler, "site.jhp", "preview"])
}
```

The producer receives the literal arguments followed by a private
directory inside `out/site`. Save this example as `site.jhp` and run
`jihoop build site`.

```text
import std.arena { release }
import std.build { context, fresh_directory, mkdir, publish_file }
import std.testing { expect }

fn main(argc: i64, argv: **u8) {
    let ctx = context(argc, argv)
    defer release(ctx.mem)
    expect(ctx.args.len == 2)
    let work = ctx.args[1]
    expect(fresh_directory(ctx, "out/site", work))
    mkdir(ctx, format(ctx.mem, f"{work}/dist"))
    publish_file(ctx, format(ctx.mem, f"{work}/dist/index.html"), ctx.args[0])
    publish_file(ctx, format(ctx.mem, f"{work}/index.txt"), "dist/index.html\n")
}
```

`fresh_directory(ctx, base, dir)` checks that `dir` is an empty directory
directly inside `base`. It rejects symlinks and nested paths. This guards
against accidentally writing into an existing tree when running the
producer directly.

List distinct, immediate child names. Each output must be a regular
file or directory and match the kind of any previous output. A failed
command leaves existing outputs alone. After exit zero, Jihoop moves
the named entries one at a time, rolling back earlier moves if a later
one fails. Other files in the destination stay in place. If cleanup
or rollback fails, the diagnostic names the directory to inspect.
Run one publisher at a time for the same outputs.

## Move an existing project

Move the build targets you need into `build.jhp` and register their
checks in `tests/main.jhp`. Port `.jhps` scripts to ordinary Jihoop syntax
before running them as `.jhp`. The compiler reads `.jhp` files directly.
See [scripts](script.md) for concrete examples and [testing](testing.md)
for test declarations. For programs installed from source, see
[jihoop install and jihoop tool](tools.md).
