# Install and stage programs

On Linux, macOS and Windows, `jihoop install` builds a command from a local
file, a project or a Git repository. `jihoop stage` prepares a directory
you can test or distribute. Both compile the selected entry with `-O3`
and read [project declarations](project.md) directly. Neither runs
`build.jhp`, `ci.jhp` or an install script. Only run tools you trust.

## Find a command or library

The compiler includes a small bilingual catalog. Searching reads no
configuration or checkout and works offline. A result shows the command,
description, Git URL and any alternate entry point.
Search matches canonically equivalent Unicode spellings.

```sh
jihoop tool search
jihoop tool search shell
jihoop tool search CSV
jihoop install jsh
jihoop install jtop
printf 'Code Jihoop code\n' | jihoop tool run jtop -- 1
```

The last command prints `code 2`. `jtop`, `jsales` and `jlogs` are
[Jihoop scripts](script.md) installed as native commands. Use
`jihoop install jproof` for the standalone proof checker. Library results
use `jihoop add` inside a project, for example `jihoop add image`.

On Linux, `jihoop install jwc` installs the [JWC Wayland compositor](https://github.com/jihoop-lang/jwc)
and its [companion](#include-runtime-files) `jwc-shell`. Start `jwc` in
an existing Wayland session. The desktop uses Vulkan.

A bare catalog name selects its Git repository even when the current
directory contains a folder with that name. Use `jihoop install ./jsh`
to select the local folder. By default these names follow branch `main`.
For project dependencies from `jihoop-lang`, `jihoop fetch` refreshes the
branch cache. Only external Git dependencies get entries in `jihoop.lock`.
Choose `--tag`, `--branch` or `--rev` to override it when installing.
Check the URL and revision with `jihoop tool info jsh`. Updates use
the source recorded at installation. A project or tool outside the
catalog works with its normal path or Git URL on any supported host.

If `foloi` is missing locally, `jihoop install foloi` suggests
`jihoop install folio` and stops before creating an installation directory.
If you have a local folder named `foloi`, Jihoop uses that folder.
Suggestions never change the name or run a command for you.

## Try a local command

This example keeps the installation inside a new project. You can run it
without changing `PATH`.

```sh
jihoop init hello
cd hello
export JIHOOP_PREFIX="$PWD/out/tools"
jihoop install . --offline
jihoop tool list
jihoop tool doctor
jihoop tool info hello
jihoop tool path hello
jihoop tool run hello -- "two words" ""
jihoop tool update hello --offline
jihoop tool remove hello
unset JIHOOP_PREFIX
```

`tool run` forwards each argument after `--`, including empty strings, and
returns the program's exit status. For a command available from any
project, use the default prefix `$HOME/.local` and add its `bin` directory
to `PATH`. Windows also accepts `USERPROFILE` when `HOME` is unavailable.
Choose another absolute prefix with `JIHOOP_PREFIX` or pass it explicitly.

```sh
jihoop install . --prefix "$PWD/out/tools"
jihoop tool --prefix "$PWD/out/tools" run hello
```

For installation help, run `jihoop tool --prefix "$PWD/out/tools" install --help`.
Use `--ko --help` for Korean. Help does not open the installation directory.
To pass `--help` to the installed program, put it after `--`, as in
`jihoop tool --prefix "$PWD/out/tools" run hello -- --help`.

`jihoop tool install` is another spelling of `jihoop install`. A project
supplies the command name, version, entry and runtime files. For a single
file, `jihoop install scripts/report.jhp` uses the command name `report`.
Use `--name NAME` to choose a different name. To select another program
in a project, use `--entry tools/check.jhp`. It uses the project's
dependencies and skips the main program's version, data and companions.

An explicit local directory such as `./current` can be a symbolic link.
For both `jihoop install ./current` and `jihoop install ./current/report.jhp`,
Jihoop records the resolved directory. If you point `current` elsewhere,
`tool update` still uses the original directory. Run `jihoop tool info report`
to see the recorded source.

If the recorded directory itself now leads elsewhere through a link, or
the source changes from a file to a directory or vice versa, the update
fails and the installed command stays usable. Standalone source files,
project entries and runtime files must be regular files.

## Install Jihoop from a checkout

At the root of a Jihoop checkout on Linux, bootstrap the compiler once.
The project's [declaration](../project.jhp) includes the standard library,
manual and license. This example uses a separate prefix for the new copy.

```sh
./bootstrap/stage1
export JIHOOP_PREFIX="$PWD/out/my-tools"
out/jihoop install . --offline
"$JIHOOP_PREFIX/bin/jihoop" --version
"$JIHOOP_PREFIX/bin/jihoop" doc tasks
out/jihoop tool update jihoop --offline
unset JIHOOP_PREFIX
```

After changing the checkout, repeat the update with the same prefix to
rebuild the installed compiler. For the separate proof checker, run
`out/jihoop build jproof --offline` to create `out/jproof`.

## Install a project dependency

From `hello`, run `jihoop init ../formatter` to create another program.
Declare it in `hello/project.jhp` under a local name.

```text
pub fn dependencies() = [path("fmt", "../formatter")]
```

Use `@fmt` to install that direct dependency. The installed command takes
its name from the package. Pass `--name` to choose your own.

```sh
export JIHOOP_PREFIX="$PWD/out/tools"
jihoop install @fmt --offline
jihoop tool info formatter
jihoop tool run formatter
jihoop tool update formatter --offline
jihoop tool remove formatter
unset JIHOOP_PREFIX
```

The same command works for a `git(...)` declaration. Set its selector
in `project.jhp`. Jihoop uses the declaring project's cache and any external pins for
the tool, its imports and its resources. To advance a branch, run
`jihoop update fmt` in that project, then `jihoop tool update formatter`.
The latter reopens the recorded project directory from any working
directory. If the declaration disappears, the old command keeps working.

To install a tool in a fresh CI environment, add `jihoop` to the
`std.ci` import in `ci.jhp` and define a job.

```text
pub fn tools(ctx: *Context) {
    jihoop(ctx, ["install", "@fmt", "--offline"])
    jihoop(ctx, ["tool", "run", "formatter"])
}
```

Try `JIHOOP_PREFIX="$PWD/out/ci-tools" jihoop ci tools --offline` with a
new prefix. For a persistent installation use `tool update` on later runs.

## Install from Git

Use your repository's HTTPS URL or a `file:///` URL. The following
examples use a placeholder host. Git must be on `PATH` for downloads.

```sh
jihoop install https://git.example.org/team/report.git --tag v1.0.0
jihoop install https://git.example.org/team/report.git --branch main --name report-dev
jihoop tool info report-dev
jihoop tool update report-dev
```

Omit the selector to track the repository's default branch. A branch or
tag is resolved again on update. To pin a commit, use `--rev` with the
full lowercase commit ID. For a local repository, `jihoop install ./repo`
builds the working tree and `jihoop install ./repo --branch main` builds
the committed branch. The program's [package dependencies](packages.md)
use its own lock file and cache.

`jihoop tool update NAME --offline` rebuilds local files or reuses the
last recorded Git commit. An initial offline Git install requires a
cached `--rev`. All Git dependencies must also be cached. Use
`jihoop tool update --all` to update every command in the prefix. It
updates the running compiler last so every program builds with the same
toolchain. If one command fails to build or has a missing or unreadable
installation record, the remaining updates still run. The batch returns
status 1 if any command failed. Use `jihoop tool doctor` to check the
installations that need attention.

```sh
jihoop tool update --all --offline
jihoop tool doctor
```

`jihoop update` and `jihoop remove` manage dependencies of the current project.

## Check installed commands

If you have a command named `report`, `jihoop tool run repotr` can suggest
`report`. Jihoop looks only in the selected prefix. It skips ambiguous
matches and leaves the command untouched. Even `tool update` and
`tool remove` leave a missing prefix alone.

Run `jihoop tool doctor` to see the command directory and an `ok` or
`broken` result for each installation. To check just one, use
`jihoop tool doctor report-dev`. It reads the installation record, checks
that the public command still belongs to Jihoop and compares the installed
executable with its recorded SHA-256 when available. It leaves the program
and its sources alone and works offline. A failed check returns status 1.
The check covers the public command and main executable. Check companion
programs and data files separately and decide whether you trust the source.

`jihoop tool outdated` shows one line per changed Git revision, for example
`report-dev    a12bc345 -> 6789def0`. It queries the default branch,
branches and tags with Git without downloading the new checkout. Local
paths and direct `--rev` installs are skipped. A Git tool installed from
`@alias` follows the declaring project's cached `jihoop-lang` ref, external
pin or explicit `rev`. Run `jihoop fetch` in the project to refresh its
`jihoop-lang` refs before checking for tool updates.

The report leaves installed commands and project files unchanged. Status
0 means the checks succeeded, including when updates are available. A
failed lookup, a missing project pin or a remote check blocked by
`--offline` produces a diagnostic and status 1. To install a listed
revision, use `jihoop tool update NAME`. A moving reference may have
changed again by then.

## Move programs from jpm

Both managers default to `$HOME/.local/bin` and keep separate installation
records. Choose a fresh prefix to try the replacement before removing an
existing command. For a checkout named `report`, run

```sh
export JIHOOP_PREFIX="$HOME/.local/jihoop-tools"
jihoop install ./report --name report
jihoop tool doctor report
jihoop tool run report
```

Keep `JIHOOP_PREFIX` set for future updates and put `$JIHOOP_PREFIX/bin`
first on `PATH` to use the new command. Remove the old copy with its
original manager once you have tested the new one. For a source library,
declare a [project dependency](packages.md) with
`jihoop add NAME git URL` or `jihoop add NAME path DIR`.

## Include runtime files

In the `hello` project, create `manual.txt` and an `assets` directory.
Save `println(42)` in `src/worker.jhp` for a small helper program.
Add this function to `project.jhp`.

```text
pub fn resources() = [
    file("manual.txt", "share/hello/manual.txt"),
    tree("assets", "assets"),
    companion("src/worker.jhp", "hello-worker"),
]
```

The `file` and `tree` destinations start at the root of the staged directory.
Sources start at the project root or a declared dependency, such as
`tree("@icons/assets", "assets")`. Use regular files and directories,
with no symbolic links or `..` components. Each output file, including
each executable, must have its own name.

`companion` builds a local `.jhp` source with the same target, dependencies
and optimization as the main program. `jihoop install` exposes only the
main command in the prefix's `bin` directory. `--name` changes that command
and leaves `hello-worker` unchanged. If a helper fails to compile, an
update leaves the previous bundle in place.

If copying a tree fails, the error identifies the file and its destination.
For example, if two resources would create `assets/dark/logo.svg`, you may
see `cannot copy resource @icons/assets/dark/logo.svg to assets/dark/logo.svg: destination already exists`.
Choose a different destination for one of the declarations in `resources()`.
The failed copy leaves the previous installation in place.

```sh
jihoop stage --offline --dest out/bundle
out/bundle/bin/hello
out/bundle/bin/hello-worker
jihoop stage --offline --target windows --dest out/windows
```

The first bundle includes `share/hello/manual.txt` and `assets/`. Its
`bin/hello-worker` prints `42`. The Windows bundle uses `bin/hello.exe`
and `bin/hello-worker.exe`. When staging for Windows,
Jihoop checks for conflicting paths even on a case-sensitive host. It treats
uppercase and lowercase ASCII letters alike, so a resource targeting
`Bin/HELLO.EXE` would conflict with the program. Keep the spelling of
non-ASCII names consistent across platforms too.

See [targets](targets.md) for other platforms. Choose a fresh destination
each time. Staging creates missing parent directories and leaves an
existing destination alone.

To make this a named build target, add `stage` to the `std.build` import
in `build.jhp` and add the following function.

```text
pub fn dist(ctx: *Context) {
    stage(ctx, "out/dist")
}
```

Run `jihoop build dist --offline`. The
[build helper](../lib/std/build.jhp) forwards the target and offline
setting to `jihoop stage`.

## Where files live

Each installed program has its own bundle and source record under
`share/jihoop-tools/apps/NAME` inside the prefix. Use
`std.path.executable` to locate files relative to the real executable.
The public command in `bin` is a symbolic link on Linux and macOS, or a
native launcher on Windows.

Installing refuses to overwrite an existing command. Updates prepare
the entire replacement first, so a failed build or missing file leaves
the previous version runnable. Updates keep the selected name and any
explicit entry override. Removing a tool deletes its command and bundle.
The original project and cached Git checkouts under
`share/jihoop-tools/sources` remain available.
