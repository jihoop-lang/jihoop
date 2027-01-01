# Jihoop 0.32 guides

[한국어](README.ko.md) · [Install and run](../README.md) · [What changed](releases/0.32.0.md) · [Examples](../examples/)

Run examples from the root of the unpacked package or the source
checkout. Where a guide uses `out/jihoop`, use `bin/jihoop` in the
package, or `.\bin\jihoop.exe` in PowerShell. Choose a new name for
each `-o` output. The compiler refuses to overwrite a file.

## Try a change

Start `jihoop repl examples/kernel/lamp.jhl`. Try these lines one at
a time. In the first trace the button stays down. In the second it is
released once, so the next press switches the lamp off.

```text
replay("111")
replay("101")
:type light(false, false, true)
theorem stuck(): Path(Bool, light(true, true, true), false) by decide
replay("101")
:quit
```

The first two values are `"###\n"` and `"##.\n"`. The type is `Bool`.
The checker shows why `stuck` fails. You can still evaluate the last
expression. A failed declaration leaves the session unchanged. Use
`:{` and `:}` on separate lines around a multiline declaration.

## Choose a task

| I want to | Guide |
| --- | --- |
| Write a program, work with types or check an expression | [Language](language.md), [implicit arguments](implicit.md) |
| Import a file or pin sources | [Modules, projects and packages](modules.md) |
| Read a line, write a file or handle a reply | [Native tools](tool.md), [console](../lib/console.jhl) |
| Use a queue, validate text or work with words | [Collections](../lib/data/README.md), [UTF-8](../lib/text/README.md), [words](../lib/README.md), [fixed widths](../lib/width.md) |
| Prove a law | [Tactics](tactics.md), [induction](induction.md), [indexed types](indexed.md), [rings](ring.md), [algebra](../lib/math/README.md) |
| Control allocation and stack use | [Value lifetime](memory.md), [resource limits](stack.md) |
| Export a function or boot a board | [C and C++](abi.md), [kernels and scheduling](../examples/kernel/README.md) |
| Build for a different system | [Target names](targets.md), [Windows](windows.md), [macOS](macos.md) |
| Inspect the compiler and its proof boundary | [Build from source](bootstrap.md), [compiler proofs](../proof/README.md) |
| Reuse a 0.31 module | [Supported pure syntax](pure.md), [conversion](port.md) |

## Use an editor

Run `jihoop lsp` from the folder containing `jihoop.project` as the
language server command for `.jhl` files. Use a standard input/output
transport. The server supports diagnostics, hover, go to definition,
completion and document symbols. It requests full text synchronization
with UTF-16 positions. It also checks dependent files when an open
import changes. To try a declaration without saving a file, use the
REPL or pipe a source to `jihoop check -`.
