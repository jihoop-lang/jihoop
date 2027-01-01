# Writing a native tool

[한국어](tool.ko.md) · [Targets](targets.md) · [Process library](../lib/process.jhl)

A function can describe what to do next by returning `Process`. Write
`main()`, `main(args: List[Bytes])`, or `main(args: List[Bytes], machine: U64)`.
The arguments exclude the executable name. The last form receives a
[host ID](targets.md). The compiler infers how to run the program from
its checked type. The [console library](../lib/console.jhl) works with
`do` notation for common requests.

```jhl
import "@std/console.jhl" as Console

def main() = do
    let name ← Console.readLine()
    Console.println("Hello, " ++ name ++ "!")
```

## Read a line or a file

[The example](../examples/tool.jhl) reads one line from standard input
or, given a path, reads the entire file. Run from the checkout root.

```sh
out/jihoop prove examples/tool.jhl
out/jihoop build -o out/echo-line examples/tool.jhl
printf 'one\ntwo\n' | out/echo-line
out/echo-line examples/tool.jhl
```

The pipe prints `one` followed by a newline. The last command prints
the example's source. Its theorem proves what the program returns for
any successful read. You can test the same function with a value such
as `Reply(0, "one\n")` without opening a file.

## Requests and replies

Import [process.jhl](../lib/process.jhl) for the types and helper functions.
The compiler [checks the layout](../compiler/tool_abi.jhl) of both
constructors, the reply and the callback before emitting a tool.

- `Done(status, output, error)` writes `output` to stdout and `error`
  to stderr, then exits with the supplied status.
- `Request(op, name, payload, args, resume)` asks the host for one
  operation. When it returns a reply, the host calls
  `resume(Reply(status, body))` once. Successful operation 4
  transfers control without calling `resume`.

| Op | Service | Request fields | Success |
|---|---|---|---|
| 1 | Read a regular file | `name` | File contents |
| 2 | Read stdin to EOF | | Remaining bytes |
| 3 | Create a new file | `name`, `payload` | Empty body |
| 4 | Run a native image | `payload`, `args` including program name | Replace this process or exit with child status |
| 5 | Write stdout | `payload` | Empty body |
| 6 | Read one line | | Includes LF if present |
| 7 | Create a new directory | `name` | Empty body |
| 8 | Move without replacing a destination | `name`, new path in `payload` | Empty body |
| 9 | Remove an empty directory | `name` | Empty body |
| 10 | Remove a file | `name` | Empty body |
| 11 | List a directory | `name` | NUL-terminated names in host order |
| 12 | Locate this executable | | Host path |
| 13 | Write stderr | `payload` | Empty body |
| 14 | Read exactly `len(name)` bytes from stdin | `name` | Complete message |

Reply status 0 means success, 1 means a missing path or end of input,
2 means the destination already exists, 3 means another error and 4
means an unsupported request. These are reply codes, separate from the
exit status in `Done`.

- `readLine` delivers a final line without an LF once. Another read
  at EOF returns status 1.
- `readExact("....", next)` requests four bytes. Only the length counts.
  Early EOF returns status 1 and an empty body. Use a pipe or file for
  byte protocols on [Windows](windows.md).
- Filter `.` and `..` when traversing a directory. Paths and OS arguments
  must exclude NUL. File contents may contain any bytes.

## Keeping values across requests

Capture the values you need in the continuation. The [memory manager](memory.md)
can reclaim storage while the program is running. The language server keeps
open documents this way. The [regression test](../tests/fixtures/turns.jhl)
checks a closure and a list of views after 150,000 requests.

```sh
out/jihoop run tests/fixtures/turns.jhl -- xyz
```

Run only tools you trust. They have your permissions. Host code, file
contents and OS behavior remain outside the proof kernel. On Linux,
low-level stream errors may terminate a tool directly. Running an image
requires executable `memfd` files and `execveat`.
