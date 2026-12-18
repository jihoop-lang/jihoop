# Projects and packages

Use [jihoop](../README.md#get-the-compiler) on Linux. A single
source file can still be compiled without a project or any libraries.

## Standard library

The [Linux installer](https://jihoop-lang.github.io/jihoop/#install)
includes the standard library and the manual. Once `jihoop` is on
`PATH`, `include "@std/io.jhp"` works in any project or standalone file.
The [mathematics library](math.md) is included under `@std/math/`.
Run `jihoop doc math` to find the modules for each subject.
You can skip straight to [your first application](#start-an-application).

If you built from source with `./dev`, use the [library](../lib/) and
manual in the checkout. From the repository root, run

```sh
export PATH="$PWD/out:$PATH"
```

Linux finds `../lib/` and `../docs/` relative to the real executable,
including when invoked through a symbolic link. For a manual installation,
keep the three directories together. If you already have a compiler on
its own, point it at a matching checkout with

```sh
export JIHOOP_LIB="$PWD/lib"
export JIHOOP_DOCS="$PWD/docs"
```

These settings take precedence over the installed files. Unset them
to return to the defaults. The compiler reads the standard library from
disk. See [WASI](#wasi-compiler) for the directory to preopen on that host.

## Start an application

```sh
jihoop init hello
cd hello
jihoop run
jihoop build
out/hello
```

Both runs print `Hello, jihoop!`. Use `jihoop init` without a directory
to start in the current directory. It keeps an existing `src/main.jhp` and
`.gitignore` and refuses to replace an existing `jihoop.jihoop`. A new
`.gitignore` excludes `/.jihoop/` and `/out/`. Add those lines yourself
if your project already has an ignore file.

The generated [manifest](../compiler/pkg/manifest.jhp) looks like this.

```text
package "hello" {
    version "0.1.0"
    entry "src/main.jhp"
}
```

The compiler reads declarations, double-quoted strings and jihoop
comments. The manifest has no executable statements or install scripts.
The entire `package` block is optional. The default name is `app` and
the default entry is `src/main.jhp`. A version is descriptive. It has
no effect on dependency selection. The entry must be relative to the
project directory. Dependency declarations go outside the block.

With no source argument, `run`, `build`, `check` and `emit-core` search
the current directory and its parents for the nearest `jihoop.jihoop`.
With an explicit source, the search starts in the directory containing
that file. A standalone file still works without a manifest.

```sh
jihoop check
jihoop emit-core
jihoop run -- one two
jihoop build -O3
jihoop build --target wasm32
jihoop build --target aarch64 -o hello.arm64
```

On Linux, the default output is `out/NAME` under the project directory,
with a `.wasm` suffix for WebAssembly. Pass `-o` to choose another
location relative to the working directory. As before, an explicit
source file with `build` also requires `-o`.

## Use a local library

From the `hello` directory, create a library and give it a local alias.

```sh
mkdir arithmetic
echo 'fn double(n: i64) -> i64 { n * 2 }' > arithmetic/double.jhp
jihoop check --lib arithmetic/double.jhp
jihoop add math path arithmetic
```

This appends `dep math path "arithmetic"` to `jihoop.jihoop`. Replace
`src/main.jhp` with the following program and run `jihoop run`.

```jihoop run project=local
include "@std/io.jhp"
include "@math/double.jhp"

fn main() {
    print_int(double(21))
    println("")
}
```

The result is `42`. The [complete example](../examples/packages/jihoop.jihoop)
in this checkout also works with
`out/jihoop run --offline examples/packages/src/main.jhp` from the
repository root. Path dependencies are read in place. Edits take effect
on the next run. Relative dependency paths are always relative to the
declaring manifest, including when `add` runs in a subdirectory.

An alias starts with an ASCII letter or underscore and may also contain
digits and hyphens. Package names may additionally start with a digit.
Both are limited to 128 bytes. The alias `std` is reserved for the
[standard library](#standard-library). `@std` also works for a standalone file.

## Get a library from Git

The following example uses the public jihoop repository as a library.
Run it in the `hello` project with Git on `PATH` and network access.

```sh
jihoop add release git https://github.com/jihoop-lang/jihoop.git tag v0.3.0
```

You can also add the declaration directly to `jihoop.jihoop`.

```text
dep release git "https://github.com/jihoop-lang/jihoop.git" tag "v0.3.0"
```

Now `src/main.jhp` can use the pinned library. This tag predates the
change to `.jhp`, so use the original name `option.jp` from the dependency.

```jihoop run project=release
include "@std/io.jhp"
include "@release/lib/option.jp"

fn main() {
    print_int(Some(42) |> value_or(0))
    println("")
}
```

`jihoop run` resolves the dependencies, fetches missing checkouts and
prints `42`. Use `jihoop fetch` to prepare the dependencies separately.
`check`, `build` and `emit-core` perform the same resolution. The compiler
checks the entire declared dependency graph. Only files requested by
`include` contribute declarations to a program.

| Git selector | What the first fetch resolves |
| --- | --- |
| `tag "v0.3.0"` | The commit pointed to by that tag |
| `branch "main"` | The tip of the branch |
| `rev "8ec2ef5f58777e12af9d0fc7c7fb890568c47b19"` | This exact commit |
| Omitted | The remote's default `HEAD` |

Use a full lowercase 40- or 64-digit hexadecimal commit ID for `rev`.
The [Git client](../compiler/pkg/git.jhp) supports public HTTPS URLs,
absolute `file:///` URLs and local Git repositories with paths starting
with `/`, `./` or `../`. It runs Git without prompting, global or system
Git configuration, checkout hooks or recursive submodule downloads.
A Git dependency may itself fetch HTTPS dependencies. Its path
dependencies and relative includes must stay inside its checkout.

## Reproduce a build

Commit **`jihoop.jihoop` and `jihoop.lock`**. The first Git resolution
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
| `jihoop add NAME path DIR` | Add a directory of source files. |
| `jihoop add NAME git URL [tag TAG]` | Add and fetch a Git dependency. The other selectors above work too. |
| `jihoop fetch` | Resolve the graph without compiling. |
| `jihoop update NAME` | Refresh a direct Git dependency. |
| `jihoop update` | Refresh all Git dependencies. An exact `rev` stays fixed. |
| `jihoop remove NAME` | Remove the declaration and its lock entries. Source files and caches remain. |

The cache lives in `.jihoop/deps/COMMIT/`. Treat this directory as
disposable and leave its files unmodified. A warm build checks the
detached Git HEAD and needs no Git executable. It trusts the cached
working tree. A failed download leaves previous checkouts and the
published lock intact. To refresh a damaged cache, move `.jihoop/`
aside and run `jihoop fetch` again.

`--offline` on `fetch`, `check`, `build`, `emit-core` or `run` prevents
Git downloads. A missing pin or checkout produces a diagnostic. The flag
only affects package resolution. Review a project's dependencies before
building or running its code.

## Include rules and target selection

`@math/double.jhp` starts at the directory named by `math`. A library can
have its own `jihoop.jihoop` for dependencies. Aliases in its source
refer to that library's manifest. Cycles between packages are errors.
A plain directory of source files needs no manifest.

Relative includes still start beside the including file. An include
such as `@math/double.jhp` tries `double.ARCH.jhp` first, following the
[usual target rule](targets.md#source-selection-and-validation).
Aliases only select files. All declarations still share one namespace,
so two different libraries defining the same global name conflict.

## WASI compiler

A Linux compiler can fetch dependencies for any target. The WASI
compiler runs offline. Prepare the cache with `jihoop fetch` on Linux
and preopen a directory containing the project, its lock and cache,
and `lib/` for `@std`. The preopen bounds the search for a project.
With the [Node runner](targets.md#webassembly), from the checkout root,

```sh
out/jihoop build --target wasm32 compiler/main.jhp -o out/jihoop.wasm
node scripts/wasi.cjs --dir . out/jihoop.wasm build examples/packages/src/main.jhp -o out/answer.wasm
node scripts/wasi.cjs out/answer.wasm
```

The WASI host supports `fetch --offline` to check prepared dependencies.
Use Linux for `init`, `add`, `remove`, `update` and `run`. A WASI-hosted
project build without `-o` writes beside the manifest.
