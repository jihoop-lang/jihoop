# File modules in Jihoop Lambda

[한국어](modules.ko.md) · [Language guide](README.md)

A route can use a compass without depending on how it computes a turn.
Try the [compass](examples/modules/compass.jhl), [route](examples/modules/route.jhl)
and [program](examples/modules/main.jhl) from the repository root.

```sh
out/jihoop-lambda check -- lambda/examples/modules/*.jhl
out/jihoop-lambda -o out/direction -- lambda/examples/modules/*.jhl
out/direction
```

The program prints `south`. The compiler checks the destination proof in
the client using the theorem exported by the compass.

## Visibility

```jhl
pub data Direction = North | East | South | West

def right(d: Direction): Direction =
    match d with North => East, East => South, South => West, West => North end

pub def reverse(d: Direction): Direction = right(right(d))
```

A file with an import, `pub` or `private` has its own scope. Its declarations
are private unless marked `pub`. A public `data` declaration exports its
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

## Source inputs

The native compiler receives an immutable list of named sources after
`--`. Supply every needed file once, in any order. The compiler checks
every supplied declaration, including private definitions and unrelated
theorems. An executable needs a single `def main`, or `def step` for
`stream`. Multiple candidates are an error even if private.

A relative import is resolved from the importing file's directory.
Absolute paths and names beginning with `@` refer directly to the supplied
names. For instance, `import "@math/field.jhl" as field` needs a file named
`@math/field.jhl` in the supplied set. No package registry or network
lookup takes place. The compiler normalizes repeated slashes, `.` and `..`
lexically. It does not follow symlinks to compare two paths. Missing files,
duplicate normalized paths and cycles are rejected.

## Existing programs

Plain files without imports or visibility markers retain a shared scope.
If every file is plain, they are joined with one newline between them,
just as when building the compiler itself. In a mixed build, each plain
file must contain complete declarations. It can see the other plain files,
and modules may import its own declarations by name. To keep *all* names
in a file private, mark at least one declaration `private`. Adding `pub`
to the first exported declaration also opts into file scope.
