# Project declarations

A `project.jhp` file is a Jihoop module. It names a package, describes its
dependencies and lists any files or helpers to install with its program.
You can import its public functions from a build, a test or the application.

## Read the project name

Start in a fresh directory with the native compiler.

```sh
jihoop init hello
cd hello
jihoop check --lib --offline project.jhp
```

Open `project.jhp`. The [standard package module](../lib/std/package.jhp)
defines the type of each field.

```text
import std.package *

pub fn project() = Package {
    name: "hello",
    version: "0.1.0",
    entry: "src/main.jhp",
}
```

Save this program as `about.jhp` in the same directory.

```text
import "project.jhp" { project }

let p = project()
println(p.name, p.version, p.entry)
```

`jihoop run about.jhp` prints `hello 0.1.0 src/main.jhp`. Change the version
in one place and run the program again. With no file argument, `jihoop run`
uses the entry in the record.

## Require proofs for a file or directory

Use `verified()` in `project.jhp` to apply [proof requirements](safety.md)
without passing a flag to each command. For example, put the calculations
in `src/math/` and leave the entry point that prints their results in
`src/main.jhp`. Add the following declaration after creating the directory
and the named file.

```text
pub fn verified() = ["src/math", "src/packet.jhp"]
```

The compiler checks every function in a selected module when it loads
that module, including unused private helpers. A directory includes its
subdirectories. A file includes its selected target implementation.
Selecting an `include` fragment covers the whole enclosing module. Each
imported package can declare its own paths. The setting does not load
unrelated files. Paths must exist inside the package and cannot contain
`..`. To cover the whole application in `src/`, use `["src"]`.

Save the manifest to update the editor and any live check session.
Changing the selection invalidates cached checks of the affected modules.

## List dependencies

The optional `dependencies()` function returns an array. Each item names a
local alias and a directory or Git repository. Add this function to the
module to try a local library and a Git tag. Replace the example URL with
the repository you want to use before fetching.

```text
pub fn dependencies() = [
    path("math", "../arithmetic"),
    git("colors", "https://git.example.org/team/colors.git", tag("v2.0.0")),
]
```

`jihoop deps` reads the declarations and lock without running project code,
creating a cache or contacting a remote. Its tab-separated rows show the
alias and location. A `jihoop-lang` GitHub dependency shows its selector,
such as `branch main`. External Git dependencies show the matching locked
commit or `unlocked`. Use [`jihoop deps --cache`](packages.md#inspect-the-cache-offline)
to check direct `jihoop-lang` refs and all external pins against cached HEADs.
`jihoop check --lib project.jhp` also works before the dependencies are
available. It checks the metadata against `std.package`.

The same `git` constructor works with any supported repository host.
Choose `tag("v2.0.0")`, `branch("main")`, `rev("…")` with a full commit
ID, or `head()` for the default branch. For an import such as
`import colors.palette`, the alias selects the directory and `palette`
selects `palette.jhp` inside it.

`jihoop add` edits this array after validating the new dependency.
`jihoop remove` drops the function when you remove the last dependency,
keeping its comments in the module.
A failed resolution leaves the previous declarations and lock in place.
See [Git, local checkouts and offline builds](packages.md) for examples.

## Install runtime files

Use `resources()` when the installed program needs files alongside its
executable. This example reads the assets from the same `colors` source
that supplied the code.

```text
pub fn resources() = [
    file("LICENSE", "share/hello/LICENSE"),
    tree("@colors/assets", "assets"),
    companion("src/worker.jhp", "hello-worker"),
]
```

For `file` and `tree`, the source starts at the project directory or a
declared `@alias/`. The destination starts at the installation root. Both
must stay inside their respective directories. Remove resource references
to a dependency before removing that dependency.

Use `companion` for a helper program. Give a `.jhp` source inside this
project and a command name without a directory or extension. The helper
can import the project's dependencies. `jihoop stage` and `jihoop install`
compile it alongside the main executable in `bin/`. See
[installing tools](tools.md) to stage the program and inspect its files.

## How discovery works

The compiler needs the list of dependencies before it can compile imports.
It reads a small set of literal Jihoop declarations with the normal scanner.

- Start with `import std.package *` or select the names you use, for
  example `import std.package { Package, path }`. A leading comment is fine.
- Define `pub fn project() = Package { … }` with all three fields. Use
  nonempty literal strings. Keep the entry relative to the project directory.
- Use the same `pub fn name() =` form for the optional arrays.
  Omit empty arrays. Use string literals in `verified()` and the
  constructors above in `dependencies()` and `resources()`.
- Separate fields, array items and arguments with commas or newlines.
  A trailing comma is optional.
- Put loops, conditions and external commands in [build and CI tasks](tasks.md).
  Discovery rejects statements and computed values in the manifest.

An ordinary module named `src/project.jhp` can still live inside a project.
The leading `std.package` import identifies a manifest.

The [language server](compiler.md#language-server) checks the open
`project.jhp` buffer without fetching dependencies or updating the lock.
Save the file to change how other sources resolve their imports.
On Linux, `jihoop check --watch` picks up saved entry and dependency changes.
