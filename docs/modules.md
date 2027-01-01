# File modules in Jihoop 0.32

[한국어](modules.ko.md) · [Getting started](../README.md) · [Language guide](language.md)

The [compass](../examples/modules/compass.jhl) exports a direction type
and a theorem. The [route](../examples/modules/route.jhl) re-exports
the theorem and gives the turn function a local name. The
[program](../examples/modules/main.jhl) uses both modules to prove its
destination and print `south`.

Run these shell commands from the repository root with the compiler in
`out`. On Windows the executable is `out/jihoop.exe`.

```sh
out/jihoop check examples/modules/main.jhl
out/jihoop prove examples/modules/main.jhl
out/jihoop run examples/modules/main.jhl
```

`check` succeeds silently. `prove` reports `proved 2 theorems in 3 files`.
It counts both `theorem` and `lemma` and requires at least one.

## Start from a single file

```sh
out/jihoop build -o out/direction examples/modules/main.jhl
out/direction
out/jihoop run examples/modules/main.jhl -- "two words" ""
```

Give Jihoop the entry file. It reads the local files named in its imports
and follows their imports in turn. A dependency with the same normalized
name is checked once, even if several files import it. Unreferenced files
in the directory are ignored.

`run` compiles for the current host, passes the arguments after `--` to
the program, leaves stdin available and returns the program's exit status.
In the example, the program gets two arguments, including an empty string.
This program ignores them. See [targets](targets.md) for the execution
method on each system.

Use `--target TARGET` with `build` or `object` to generate
code for a different platform. `out/jihoop targets` lists the hosts.
Use `out/jihoop targets kernel` for bootable targets.
With an explicit entry, output goes to stdout unless you specify `-o NEW`.
Choose a new filename. On Windows use `-o out/direction.exe` for the first
example.

## Project settings

Jihoop reads `jihoop.project` in the working directory. A project can
declare a default entry file, an output name, test directories and local
package directories. For example, this project would use the compass
program as its default entry.

```text
entry "examples/modules/main.jhl"
output "out/direction"
tests "tests"
tests "tests/regression"
package libmath "../libmath"
```

With no file argument, `check`, `prove`, `run`, `lock` and the code
generation commands use the project entry. Only `build` using
that default entry also uses the project's output name for a hosted target. An explicit
`-o` takes precedence. With no project entry or file argument, `check`,
`prove` and `build` read `.jhl` from stdin.
Use `-` for source on stdin even with a project. `run -` consumes stdin
to compile the program. To keep stdin for the program itself, run a
named entry. Source locks require files on disk.

`out/jihoop lock` checks the selected sources and records their paths
and SHA-256 digests in `jihoop.lock`. Use `--locked` with `check`, `prove`,
`build` or `run` to require the same source snapshot. Keep the same entries
in the same order. Use `out/jihoop lock -o NEW` to inspect an updated
lock without overwriting the old one.

## Local packages

Use `--package NAME DIR` to resolve `@NAME/` imports under a local directory.
For example, put [libmath at 830b61f](https://github.com/jihoop-lang/libmath/tree/830b61fcb6c80f5858cd5980074711e5a130b9af)
next to the Jihoop checkout. The [`.jhl` client](../examples/libmath.jhl)
can then import `@libmath/algebra/f2.jhp` directly.

```sh
out/jihoop check --package libmath ../libmath examples/libmath.jhl
printf '1\n' | out/jihoop run --package libmath ../libmath examples/libmath.jhl
out/jihoop run --package libmath ../libmath ../libmath/examples/switches.jhp
```

The client prints `0 1`. The original libmath example prints
`false true false`. See [pure `.jhp` sources](pure.md) for the supported syntax.

Repeat `--package` for additional names. Each name starts with an ASCII
letter or `_` and can also contain digits and `-`. Quote a name containing
`-` in the project file. Each name must be unique within the project file
and within the command line. A command-line mapping overrides the project
mapping. Jihoop also supplies `@std/` from the installed library when
neither specifies `std`. Run `out/jihoop path std` to see its location.
The compiler uses local files only. It never downloads dependencies or
runs build scripts.

Relative package directories start at the working directory. The path after
`@NAME/` must stay within the mapped directory after lexical normalization.
Subsequent relative imports use the importing file's own directory. Errors
show the paths that were read.

## Visibility

```jhl
pub data Direction = North | East | South | West

def right(d: Direction): Direction =
    match d with North => East, East => South, South => West, West => North end

pub def reverse(d: Direction): Direction = right(right(d))
```

A `.jhl` file with an `import`, `pub`, `private`, `module` or `mutual` declaration
has its own scope. Every braced `.jhp` file has its own scope. Declarations in these files are
private unless marked `pub`. A public `data` declaration exports its
constructors, and a public record exposes its fields. The helper `right`
above is visible only in the compass. A client can still compute with
`reverse`. Use `pub opaque` to export a checked definition whose body must
stay hidden during conversion.

Put imports before the first declaration. File names are quoted byte strings.
Use `as` for a namespace, braces for a selection, and `*` for all public names.

| Import | Result |
| --- | --- |
| `import "compass.jhl" as c` | Use `c.Direction`, `c.reverse(c.North)` and `c.West` in patterns. |
| `import "compass.jhl" { Direction, North, reverse as turnBack }` | Use `turnBack(North)`. Select constructors explicitly if needed. |
| `import "compass.jhl" *` | Use all public declarations with their original names. |
| `pub import "compass.jhl" as c` | Clients importing this file as `m` can write `m.c.reverse(m.c.North)`. |

Any import can be re-exported with `pub`. A second path to the same
declaration preserves its identity. Two different declarations sharing
one local name cause an error. Use separate aliases to disambiguate.
A local parameter can shadow a namespace. In `def read(c: Box): U64 = c.x`,
the dot projects a field of the parameter.

In braced `.jhp` files, declarations, imports and local binders can take
precedence over built-in names such as `List`, `nil`, `cons` and `same`.
For example, `List(A)` can refer to a user-defined family. In a `.jhl` client,
qualify those names as `l.List(A)` and `l.nil(A)` or give them aliases
with `import "list.jhp" { List as Seq, nil as Nil, cons as Cons }`.
This leaves `List[A]` and `nil[A]()` available for native lists.

## Source inputs

To supply the entire set of sources yourself, put `--` before the first
filename. The following commands pass the three modules explicitly.

```sh
out/jihoop check -- examples/modules/*.jhl
out/jihoop build -o out/compass-app -- examples/modules/*.jhl
```

This form skips project settings, automatic package mappings and import
discovery. Use `--package` before `--` if needed. Supply each source once.
For file modules the order is arbitrary. Jihoop checks every supplied
declaration, including private definitions and unrelated theorems.
In `run` the separator instead introduces program arguments.

## Choosing the program entry

Jihoop selects a file-level `def` by name, then checks its type. Private
definitions count. Two definitions with the chosen name are ambiguous.

| Command | Entry |
| --- | --- |
| `build` for a host, `run` | `main` if present. Otherwise exactly one of `step` and `driver`. |
| `build --target x86_64-multiboot`, `build --target aarch64-virt` | `kernel` if present, otherwise `main` |
| `object` | `main` |

A host `main` can return `Process` for interactive I/O or
`Transition` for a byte stream. For example, the [line reader](../examples/tool.jhl)
and the [newline converter](../examples/stream.jhl) each define `main`. Both work with `run` directly.

```sh
printf 'one\ntwo\n' | out/jihoop run examples/tool.jhl
printf 'left\r\nright\r' | out/jihoop run examples/stream.jhl
```

The first command prints `one`. The second prints `left` and `right`
on separate lines with LF endings.

## Resolving import paths

A relative import starts at the importing file's directory. Write `/` in
import paths on all platforms. An import beginning with `/` or an unmapped
`@NAME/` is used directly. For instance, without a package named `math`,
`import "@math/field.jhl" as field` looks for a local `@math` directory
under the working directory. With an explicit source list you must include
`@math/field.jhl` yourself.

The compiler normalizes repeated slashes, `.` and `..` lexically. It does
not resolve symlinks when comparing paths or equate absolute names with
relative ones. Missing modules, duplicate normalized module paths in an
explicit list and import cycles are rejected.

Use `out/jihoop imports examples/modules/main.jhl` to inspect just the
direct imports without checking bodies. The command uses the compiler's
import parser and emits one record per input in order. Each record contains
the normalized source name, its normalized direct imports in declaration
order and one empty field. Every field ends with a NUL byte. Even a source
with no imports ends in two NULs.

## Existing programs

Plain `.jhl` files without imports, visibility markers, `module` blocks or
`mutual` groups share a scope. When every file is plain, the compiler
joins them with a newline between each pair,
just as when building the compiler itself. In a mixed build, each plain
file must contain complete declarations. It can see the other plain files,
and modules may import its own declarations by name. To keep *all* names
in a file private, mark at least one declaration `private`. Adding `pub`
to the first exported declaration also opts into file scope.
If a plain file depends on another without an import, supply both with
`out/jihoop check -- FILE1 FILE2` or import both from the entry file.

## Nested namespaces

A `module` block groups definitions in one source file. A member can
use the file's imports, other members of the block and declarations in
enclosing scopes. The block and each member have their own visibility.
Here a client can call `Offset.Example.read(2)`. Only code inside
`Offset` and its children can use `base`.

```jhl
pub module Offset {
    def base(): U64 = 40
    pub module Example {
        pub def read(n: U64): U64 = base() + n
    }
}

theorem answer(): Path(U64, Offset.Example.read(2), 42) = refl
```

An importing file may select the namespace using
`import "offset.jhl" { Offset as O }`, then call `O.Example.read(2)`.
A public import can re-export it under the same name or an alias.
Sibling namespaces can each declare their own type with the same
spelling. The types retain distinct identities. A `main` inside a
namespace cannot serve as the program entry. Private members and unused
proofs go through the usual checker.

The [store](../examples/namespaces/store.jhl) puts a `pub mutual` group
inside a namespace. The [client](../examples/namespaces/main.jhl) matches
on qualified constructors. The two families use explicit return clauses
and induction hypotheses for their fields and indices.

```sh
out/jihoop check examples/namespaces/main.jhl
out/jihoop run examples/namespaces/main.jhl
```

The program prints `42`. Native `.jhl` and pure `.jhp` files both accept
plain module blocks and `mutual` groups. A block retains its source
file's expression and binder syntax. Put file imports before the first
declaration.

## Parameterized modules

A module can share a dependent list of parameters across several
definitions and proofs. Each parameter can mention the preceding ones.
The [choice module](../examples/namespaces/choice.jhl) takes two values
of one type. A shortened version looks like this.

```jhl
pub module Choice[A: Type](yes: A, no: A) {
    def pick(b: Bool): A = if b then yes else no
    pub def read(b: Bool): A = pick(b)
    pub theorem whenFalse(): Path(A, read(false), no) = refl
}

module Invert = Choice(false, true)
module Label = Choice[Bytes]("urgent", "normal")
theorem defaultLabel(): Path(Bytes, Label.read(false), "normal") = Label.whenFalse()
```

`Choice(false, true)` infers `A = Bool`. Use brackets to supply an argument
explicitly. A module with only bracketed arguments still requires the
final parentheses, as in `module Text = Identity[Bytes]()`. Both a module
and its members can have their own universe parameters and implicit
arguments. In the [example](../examples/choices.jhl) the member `Queue.map`
infers the result type of a formatting function.

```sh
printf '!hello\n' | out/jihoop run examples/choices.jhl
```

The output is `!urgent !hello` followed by a newline. The executable
uses ordinary functions. It needs no module object at run time.

Only an instance such as `Label` exposes the public members. The helper
`pick` stays private. To let another file supply the arguments, export
the family with `pub module Choice...`. To expose a fixed instance,
use `pub module Label = Choice(...)`. Two instances share an opaque
member when their family and all arguments, including levels, agree.
An opaque member still hides its body during conversion.

The checker validates every parameter, every instance and every member,
including unused proofs. Parameterized bodies accept `def`, `theorem`
and `opaque`, plus `lemma` in native files. Define data, nested modules
and recursive helpers in an enclosing scope. Cycles through instances
or members are rejected. File imports stay at the top level. [`out/jihoop port`](port.md)
preserves module headers and instances and checks the generated tree.
