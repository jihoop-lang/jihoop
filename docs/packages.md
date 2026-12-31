# Projects and packages

Use [jihoop](../README.md#get-the-compiler) on Linux, macOS or Windows. A single
source file can still be compiled without a project or any libraries.

For a `.jihoop` application, a proof and a [pure manifest](project.md),
run `jihoop init --checked hello` and `jihoop -C hello ci --offline`.
The walkthrough below creates a systems program in a `.jhp` file.

## Installed libraries

The [Linux installer](https://jihoop-lang.github.io/jihoop/#install)
ships two libraries alongside the compiler and manual. Each directory
inside `lib/` has its own import prefix.

| Directory | Example | Contents |
| --- | --- | --- |
| `lib/std/` | `import "@std/io.jhp" as io` | Portable functions, records, Option and Result |
| `lib/libjihoop/` | `import "@libjihoop/platform.jhp" as os` | Runtime and target-specific operations |

Use `import std.number` for decimal formatting or `import std.utf8`
to decode individual scalars. The [library reference](api.md) also
covers bounded file reads, environment variables and Linux-specific modules.

Both work in standalone files and projects. See [modules and
visibility](modules.md) for the import syntax.
You can skip straight to [your first application](#start-an-application).

If you built from source with `./bootstrap/stage1`, use the [library](../lib/) and
manual in the checkout. From the repository root, run

```sh
export PATH="$PWD/out:$PATH"
```

Native hosts find `../lib/` and `../docs/` relative to the executable.
Linux and macOS resolve symbolic links first. For a manual installation,
keep the three directories together. If you already have a compiler on
its own, point it at a matching checkout with

```sh
export JIHOOP_LIB="$PWD/lib"
export JIHOOP_DOCS="$PWD/docs"
```

These settings take precedence over the installed files. Unset them
to return to the defaults. `JIHOOP_LIB` points to the directory containing
`std/` and `libjihoop/`. See [WASI](#wasi-compiler) for the directory to preopen on that host.

On Windows, an optional installed library can use a marker without requiring
symlink privileges. When `lib/NAME` is missing the compiler reads
`lib/NAME.path`, a regular file containing one absolute UTF-8 directory
path with no newline. It follows up to two markers so updating a library
can change the source directory without rebuilding the tools that use it.
Project dependencies have priority. The compiler never uses a marker for
`std` or `libjihoop`.

To use the mathematical library, run these commands inside your project.
You can then import modules under `@libmath/` as in the [libmath guide](https://jihoop-lang.github.io/libmath/docs/math/).

```sh
jihoop add libmath git https://github.com/jihoop-lang/libmath.git branch main
jihoop fetch
```

## Start an application

```sh
jihoop init hello
cd hello
jihoop run
jihoop test
jihoop build
out/hello
```

Both runs print `Hello, jihoop!`. The generated [test](testing.md) checks that
greeting. `jihoop ci` checks, tests and builds the application using the
[steps in `ci.jhp`](tasks.md).

Use `jihoop init` without a directory to start in the current directory.
It keeps existing files and refuses to replace `project.jhp`.
It writes the example build, test and CI files only when
creating `src/main.jhp` in a project without `build.jhp`, `ci.jhp` or
`tests/`. A new `.gitignore` excludes `/.jihoop/` and `/out/`. Add those
lines yourself if you already have an ignore file.

Open the generated [project declaration](project.md) in `project.jhp`.

```text
import std.package *

pub fn project() = Package {
    name: "hello",
    version: "0.1.0",
    entry: "src/main.jhp",
}
```

The compiler reads literal Jihoop declarations without running the module.
Use `jihoop check --lib project.jhp` to type-check it even before fetching
dependencies. The version describes this package. Git selectors determine
which dependencies to fetch. The entry is relative to the project directory.

With no source argument, `run`, `build`, `check` and `emit-core` search
the current directory and its parents for the nearest `project.jhp`.
With an explicit source, the search starts in the directory containing
that file. A standalone file still works without a manifest.
On a native host, `jihoop build` runs the public `build` function in
`build.jhp` if present. Use `jihoop build --project` to compile the
declared entry directly.

```sh
jihoop check
jihoop emit-core
jihoop run -- one two
jihoop build -O3
jihoop build --target wasm32
jihoop build --target aarch64 -o hello.arm64
```

On native hosts, the default output is `out/NAME` under the project directory.
Windows targets add `.exe` and WebAssembly adds `.wasm`. Pass `-o` to choose another
location relative to the working directory. As before, an explicit
source file with `build` also requires `-o`.

## Use a local library

From the `hello` directory, create a library and give it a local alias.

```sh
mkdir arithmetic
cat > arithmetic/double.jhp <<'EOF'
pub fn double(n: i64) -> i64
    requires -4611686018427387904 <= n <= 4611686018427387903
    ensures result == n * 2
= n * 2
EOF
jihoop check --lib arithmetic/double.jhp
jihoop add math path arithmetic
```

This adds `path("math", "arithmetic")` to the array returned by
`dependencies()` in `project.jhp`. Run `jihoop deps` to see it. Replace
`src/main.jhp` with the following program and run `jihoop run`.

```jihoop run project=local
import "@math/double.jhp" as arithmetic

println(arithmetic.double(21))
```

The result is `42`. Try passing `4611686018427387904` to `double`. The
compiler rejects the call because the result would overflow `i64`.
Update the greeting test to expect `"42\n"` before running `jihoop ci`.
The [complete example](../examples/packages/project.jhp)
in this checkout also works with
`out/jihoop run --offline examples/packages/src/main.jhp` from the
repository root. Path dependencies are read in place. Edits take effect
on the next run. Relative dependency paths are always relative to the
declaring manifest, including when `add` runs in a subdirectory.

In `examples/packages/`, run `jihoop build info` to see the name and
version imported from `project.jhp`. Run `jihoop ci --offline` to exercise
the library and the application together.

An alias starts with an ASCII letter or underscore and may also contain
digits and hyphens. Package names may additionally start with a digit.
Both are limited to 128 bytes. The alias `std` is reserved for the
[standard library](#installed-libraries).

## Get a library from Git

The following example uses the public jihoop repository as a library.
Run it in the `hello` project with Git on `PATH` and network access.

```sh
jihoop add release git https://github.com/jihoop-lang/jihoop.git tag v0.26.0
```

You can also add this item to the `dependencies()` array in `project.jhp`.

```text
git("release", "https://github.com/jihoop-lang/jihoop.git", tag("v0.26.0")),
```

Import the public names from the pinned checkout in `src/main.jhp`. The
`@release` prefix selects the dependency declared above.

```jihoop run project=release
import "@std/io.jhp" { print_int, println }
import "@release/lib/std/option.jhp" { Some, value_or }

fn main() {
    print_int(Some(42) |> value_or(0))
    println("")
}
```

`jihoop run` resolves the dependencies, fetches missing checkouts and
prints `42`. Use `jihoop fetch` to prepare the dependencies separately.
`check`, `build` and `emit-core` perform the same resolution. The compiler
checks the entire declared dependency graph. Only files reached through
`import` or `include` contribute declarations to a program.

| Git selector | What the first fetch resolves |
| --- | --- |
| `tag("v0.26.0")` | The commit pointed to by that tag |
| `branch("main")` | The tip of the branch |
| `rev("c324885cd4a7c24cde647176a4fc7e0cfead4eea")` | This exact commit |
| `head()` or no selector on `jihoop add` | The remote's default `HEAD` |

On the command line, pass the selector and its value as separate arguments,
such as `tag v0.26.0`, `branch main` or `rev COMMIT`.
Use a full lowercase 40- or 64-digit hexadecimal commit ID for `rev`.
The [Git client](../compiler/pkg/git.jhp) supports public HTTPS URLs,
absolute `file:///` URLs and local Git repositories with paths starting
with `/`, `./` or `../`. It runs Git without prompting, global or system
Git configuration, checkout hooks or recursive submodule downloads.
A Git dependency may itself fetch HTTPS dependencies. Its path
dependencies, relative imports and includes must stay inside its checkout.

## Reproduce a build

Commit **`project.jhp` and `jihoop.lock`**. The first Git resolution
creates the lock with the full commit ID of each Git request. A fresh
checkout uses those commits even if a tag or branch has moved. If the
remote no longer serves a pinned commit, fetching it fails. Local path
dependencies use the files on disk and need to be distributed separately.

```sh
jihoop fetch
jihoop run --offline
jihoop build --offline -O3
jihoop update release
jihoop remove release
```

| Command | Effect |
| --- | --- |
| `jihoop deps [list]` | Show direct aliases, source locations and Git pins without fetching. |
| `jihoop deps --cache` | Compare the Git pins in the lock with cached checkouts, including transitive pins. |
| `jihoop deps --tree` | Show the dependency tree, including nested paths and pinned Git commits. |
| `jihoop deps --json` | Print the same graph as a versioned JSON object. |
| `jihoop path NAME` | Print the local directory for an alias or a path of aliases such as `gui/image`. |
| `jihoop add NAME` | Expand a [catalog package](tools.md) to its Git URL and `main` branch and lock the commit. |
| `jihoop add NAME path DIR` | Add a directory of source files. |
| `jihoop add NAME git URL [tag TAG]` | Add and fetch a Git dependency. The other selectors above work too. |
| `jihoop fetch` | Resolve the graph without compiling. |
| `jihoop fetch --locked` | Prepare the pinned checkouts and fail if the lock does not match the graph. |
| `jihoop update NAME` | Refresh a direct Git dependency. |
| `jihoop update` | Refresh all Git dependencies. An exact `rev` stays fixed. |
| `jihoop remove NAME` | Remove the declaration and its lock entries. Source files and caches remain. |

For example, if you declared `math`, `jihoop path maht` can suggest
`math`. Jihoop checks aliases declared by the current package and skips
ambiguous matches. For `jihoop path gui/imgae`, it looks inside `gui`
and can suggest `gui/image`.
Even `jihoop remove maht` stops without editing the project. For a catalog
name, `jihoop add libmtah` suggests the full command `jihoop add libmath`.

### Inspect the dependency graph offline

Run `jihoop deps --tree` to find out which package brings in a dependency.
In [examples/packages](../examples/packages/project.jhp) it prints

```text
answer "0.1.0"
  math path "arithmetic"
```

Each line starts with the alias path from the root. For example,
`panel/math` means `panel` declares `math`. Jihoop follows declarations
in order, expanding each directory once. A line ending in `-> panel/math`
shares that directory and its dependencies. Git lines show the requested
selector and the full pinned commit.

Use `jihoop deps --json` for scripts. Version 1 has a numeric `version`,
a `root` package and a flat `dependencies` array in the same depth-first
order. Each entry has a `key` (the alias path), `kind` (`path` or `git`)
and `location` as declared. Git entries add `commit`, `selector` (`head`,
`branch`, `tag` or `rev`) and, except for `head`, `reference`. The first
visit includes `package`, with the same `name`, `version` and `entry` fields
as `root`, or `null` for a plain directory. Later visits have a `shared`
key pointing to the first visit. Follow that key to find the children.

Both views check the entire graph like `jihoop fetch --locked --offline`.
Every Git alias, including a shared path or an exact `rev`, needs a matching
pin and a cached checkout. A project with only path dependencies needs
no lock. Jihoop reads declarations without running Git or project code.
It skips entry file checks and writes no files. If resolution fails or the
output exceeds 16 MiB, it reports the error on standard error and exits
with status 1, leaving standard output empty.

### Inspect the cache offline

Run `jihoop deps --cache` to see which recorded checkouts are missing
before an offline build. It works without Git and leaves the project and
cache untouched. It prints one tab-separated row per pin in lock order.
The columns are status, dependency path (for example `widget/math`), full
commit ID and source location. You can see the pins below `widget` even
when its own checkout is missing.

| Status | Meaning |
| --- | --- |
| `cached` | The checkout directory has a detached Git HEAD matching the pin. |
| `missing` | There is no checkout directory at the expected path. |
| `invalid` | The path or HEAD is unreadable, has the wrong type or does not match the pin. |

The command returns status 1 for missing or invalid checkouts. It also
fails and reports missing or stale direct Git pins and removed root aliases
on standard error, even if all recorded commits are cached. With no
dependencies and no pins, it prints nothing and succeeds. A missing
`jihoop.lock` is an error for a direct Git dependency. With only direct
path dependencies, it prints a note and succeeds.

The inventory trusts working tree contents and skips nested manifests.
Use `jihoop fetch --locked --offline` to check the entire graph against
the lock, including dependencies of local directories.

### Check a lock in CI

After checking out a trusted project, run these commands in its root.

```sh
jihoop fetch --locked
jihoop ci --offline
```

`fetch --locked` never creates or rewrites `jihoop.lock`. It checks the
URL, selector and commit for every Git dependency, including transitive
paths and exact `rev` requests. A project with only path dependencies
needs no lock. If a pin is missing, obsolete or inconsistent, run
`jihoop fetch` locally, review the changes and commit the updated lock.

By default the first command can download missing checkouts at their
pinned commits. Use `jihoop fetch --locked --offline` to check an existing
cache without downloading, or combine `--locked` with `--local` below.

### Testing changes across repositories

On native hosts you can use trusted local Git repositories for direct
and transitive dependencies. The manifest and the URL in the lock stay portable.

```sh
jihoop fetch --local math ../libmath --local tui ../tui
jihoop path math
jihoop update math --local ../libmath
jihoop build --offline
```

`fetch --local NAME DIR` uses the exact matching pin or the manifest's
`rev`. Repeat the option for multiple sources. `update NAME --local DIR`
resolves the declared branch, tag or HEAD in that repository and refreshes
the pin. A `rev` remains fixed. Both commands use Git commits, ignoring
uncommitted files. Other Git dependencies must already be cached. There is
no remote fallback. Publish new commits to the declared URL before sharing
the updated lock with someone who will fetch from that URL.

If an app depends on `gui` and only `gui` depends on `image`, use
`gui/image` for the nested dependency. Suppose you committed a new
`image` revision, pinned it with `rev` in `gui` and pinned that `gui`
commit in the app. Run these commands from the app directory.

```sh
jihoop fetch --local gui/image ../image --local gui ../gui
jihoop path gui/image
jihoop fetch --locked --offline
```

The first command reads the parent's committed manifest before fetching
the child, in either option order. It can create or refresh the app's
`jihoop.lock` using the declared revisions. A branch, tag or HEAD still
needs a matching pin for the supplied key. An unknown key, a conflicting
pin on a shared path or a missing checkout leaves the old lock intact.
Only direct aliases can be selected for `update`.

To restore a complete lock without writing it, use
`jihoop fetch --locked --local gui ../gui --local gui/image ../image`.
Find recorded keys with `jihoop deps --cache`. The command fetches the
recorded commits even if local branches have moved.

For example, suppose an editor already pins `gui` and you add `jterm`.
If `jterm` requests the same HTTPS URL and branch for `gui`,
`jihoop update jterm --local ../jterm` reuses the pinned commit for the
new `jterm/gui` entry, even when `jterm` comes first in the manifest.
With an empty cache, `jihoop fetch --local jterm ../jterm --local gui ../gui`
can fill both `gui` entries from one checkout. A named update keeps other
matching pins fixed. If `jterm/gui` pins a different commit, that commit
must already be in the cache or have its own `--local jterm/gui DIR` source.

Suppose a local `path("widget", "../widget")` adds a dependency on that
same `gui` branch. If `widget/gui` has no pin yet, `jihoop update gui --local ../gui`
can use the new commit for both paths, even when `widget` is listed first.
The next named update leaves the existing `widget/gui` pin in place.

Use `jihoop path NAME` to get a directory in a script. For example,
`math=$(jihoop path math)` gets a direct dependency. To follow a transitive
dependency, copy its key from `jihoop deps --tree` or `jihoop deps --json`.
If your project uses `gui` and `gui` declares `image`, run
`jihoop path gui/image`. Each name refers to a dependency of the preceding
package. A direct `image` may point to a different commit.

The command follows only the requested aliases. It works even if another
dependency is missing. It never downloads files or changes the manifest
or lock. Each Git step needs a cached checkout matching its full key in the
root lock or a fixed `rev`. A native host normally prints an absolute path.
WASI prints a path relative to the preopened directory.

The cache lives in `.jihoop/deps/COMMIT/`. Treat this directory as
disposable and leave its files unmodified. A warm build checks the
detached Git HEAD and needs no Git executable. It trusts the cached
working tree. A failed download leaves previous checkouts and the
published lock intact. If Git cannot start, Jihoop removes the temporary
reference file or checkout. Restore Git on `PATH` and retry the command.
To refresh a damaged cache, move `.jihoop/`
aside and run `jihoop fetch` again.

`--offline` on `fetch`, `check`, `build`, `emit-core` or `run` prevents
Git downloads during package resolution. Review a project's dependencies
before building or running its code.

If `jihoop build --offline` fails, look for the dependency path in the error.
For example, `widget/math` means `math` inside `widget`. If the lock is missing
or its pin no longer matches the URL or selector, run `jihoop fetch` online
and review the new lock. If the error names a checkout in `.jihoop/deps/`
and the lock is current, `jihoop fetch --locked` can download that commit
without changing the lock. To update a branch offline, supply a local Git
directory, for example `jihoop update math --local ../libmath`.

## Resolving paths and selecting a target

`@math/double.jhp` starts at the directory named by `math`. A library can
have its own `project.jhp` for dependencies. Aliases in its source
refer to that library's manifest. Cycles between packages are errors.
A plain directory of source files needs no manifest.

`import math.double as arithmetic` selects `@math/double.jhp`. For
`import math` or `import "@math" as math`, publish the package's interface
in `mod.jhp` directly under the dependency directory. This is separate
from the executable entry named in the manifest. A
[grouped import](modules.md#import-a-package-or-a-file) such as
`import math { double, other as more }` works without `mod.jhp`.

To resolve `@name/file.jhp` the compiler first checks the importing
package's declared dependencies, then looks for `lib/name/file.jhp`
in the installation.
Installed files resolve their own imports independently of the application's
aliases. `std` is reserved. Relative paths start beside the source file
containing the directive.

Both `import` and `include` try `double.ARCH.jhp` first for
`@math/double.jhp`, following the [target rule](targets.md#source-selection-and-validation).
The `math` in the path selects a directory. The `as arithmetic` in the
example names a module in the current scope. Other modules can choose
different aliases.

## WASI compiler

A native compiler can fetch dependencies for any target. The WASI
compiler runs offline. Prepare the cache with `jihoop fetch` on a native host
and preopen a directory containing the project, its lock and cache,
and `lib/` for the installed libraries. The preopen bounds the search for a project.
With the [Node runner](targets.md#webassembly), from the checkout root,

```sh
out/jihoop build --target wasm32 compiler/main.jhp -o out/jihoop.wasm
node scripts/wasi.cjs --dir . out/jihoop.wasm build examples/packages/src/main.jhp -o out/answer.wasm
node scripts/wasi.cjs out/answer.wasm
```

The WASI host supports `fetch --offline` to check prepared dependencies.
Use a native host for `init`, `add`, `remove`, `update` and `run`. A WASI-hosted
project build without `-o` writes beside the manifest.
