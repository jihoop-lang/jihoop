# File modules in Jihoop Lambda

[한국어](modules.ko.md) · [Language guide](README.md)

A route can use a compass without depending on how it computes a turn.
Try the [compass](examples/modules/compass.jhl), [route](examples/modules/route.jhl)
and [program](examples/modules/main.jhl) from the repository root.

```sh
out/jihoop build jhl --offline -O3
out/jhl check lambda/examples/modules/main.jhl
out/jhl run lambda/examples/modules/main.jhl
```

The program prints `south`. The compiler checks the destination proof in
the client using the theorem exported by the compass.

## Start from a single file

On x86-64 or AArch64 Linux the `jhl` build target bootstraps the Lambda
compiler, compares two successive builds and installs `out/jhl` beside
`out/jihoop-lambda`. You can also invoke the target from a fresh checkout
with `./bootstrap/jihoop-"$(uname -m)"-linux build jhl --offline -O3`.
Keep the two executables together if you move them.

```sh
out/jhl build -o out/direction lambda/examples/modules/main.jhl
out/direction
out/jhl run lambda/examples/modules/main.jhl -- "two words" ""
```

The driver follows explicit imports to local regular files. A dependency
reached by two paths with the same normalized name is checked once.
Other files in the directory are ignored. `run` executes the checked
program from memory, passes each argument after `--` literally, leaves
stdin available and returns the program's exit status.

`build`, `object` and `stream` accept `--target x86_64` or `--target aarch64`.
They write to stdout unless given `-o NEW`. The destination must be new.

## Local packages

Use `--package NAME DIR` to resolve `@NAME/` imports under a local directory.
For example, with [libmath](https://github.com/jihoop-lang/libmath) checked
out next to Jihoop, the [Lambda client](examples/libmath.jhl) can import
`@libmath/algebra/f2.jhp` directly.

```sh
out/jhl check --package libmath ../libmath lambda/examples/libmath.jhl
printf '1\n' | out/jhl run --package libmath ../libmath lambda/examples/libmath.jhl
out/jhl run --package libmath ../libmath ../libmath/examples/switches.jhp
```

The Lambda client prints `0 1`. The original libmath example prints
`false true false`.

Repeat `--package` for additional names. Each name starts with an ASCII
letter or `_` and can also contain digits and `-`. Names must be unique.
Relative directories start at the working directory. The path after
`@NAME/` must name a file inside the mapped root after lexical normalization.
Subsequent relative imports use the importing file's own directory as usual.
Errors show the file paths that were read.

The underlying compiler accepts the same options with `check`, `build`,
`object`, `stream` and `imports`. It still needs every input file after
`--`. Neither tool loads a package manifest, runs a build script or
downloads dependencies.

## Visibility

```jhl
pub data Direction = North | East | South | West

def right(d: Direction): Direction =
    match d with North => East, East => South, South => West, West => North end

pub def reverse(d: Direction): Direction = right(right(d))
```

A `.jhl` file with an import, `pub` or `private` has its own scope. Every
braced `.jhp` file has its own scope. Declarations in these files are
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

To supply sources yourself, use the underlying compiler directly.

```sh
out/jihoop-lambda check -- lambda/examples/modules/*.jhl
out/jihoop-lambda build -o out/compass-app -- lambda/examples/modules/*.jhl
```

The native compiler receives an immutable list of named sources after
`--`. Supply every needed file once, in any order. The compiler checks
every supplied declaration, including private definitions and unrelated
theorems. An executable needs a single `def main`, or `def step` for
`stream`. Multiple candidates are an error even if private.

A relative import is resolved from the importing file's directory.
Absolute paths and unmapped names beginning with `@` refer directly to the supplied
names. For instance, `import "@math/field.jhl" as field` needs a file named
`@math/field.jhl` in the supplied set. With `jhl` this means a local
`@math` directory under the working directory. The compiler normalizes
repeated slashes, `.` and `..` lexically. It does not follow symlinks or
equate absolute names with relative ones when comparing two paths. Missing files,
duplicate normalized paths and cycles are rejected.

To discover dependencies without checking bodies, `jihoop-lambda imports
-- FILE...` reuses the same import parser. It emits one record per input
in order. Each record contains the normalized source name, its normalized
direct imports in declaration order and one empty field. Every field
ends with a NUL byte. Even a source with no imports ends in two NULs.

## Existing programs

Plain `.jhl` files without imports or visibility markers retain a shared scope.
If every file is plain, they are joined with one newline between them,
just as when building the compiler itself. In a mixed build, each plain
file must contain complete declarations. It can see the other plain files,
and modules may import its own declarations by name. To keep *all* names
in a file private, mark at least one declaration `private`. Adding `pub`
to the first exported declaration also opts into file scope.
If a plain file depends on another without an import, supply both with
`jihoop-lambda ... --` or import both from the entry file.

## Nested namespaces in native Lambda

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
spelling. The types retain distinct identities. Only a file-level
`main` can be an entry point. Private members and unused proofs go
through the usual checker.

The [store](examples/namespaces/store.jhl) puts a `pub mutual` group
inside a namespace. The [client](examples/namespaces/main.jhl) matches
on qualified constructors. The two families use explicit return clauses
and induction hypotheses for their fields and indices.

```sh
out/jhl check lambda/examples/namespaces/main.jhl
out/jhl run lambda/examples/namespaces/main.jhl
```

The program prints `42`. Native `.jhl` and pure `.jhp` files both accept
plain module blocks and `mutual` groups. A block retains its source
file's expression and binder syntax. Put file imports before the first
declaration. Parameterized module templates and the `ring` tactic are
outside this syntax.
