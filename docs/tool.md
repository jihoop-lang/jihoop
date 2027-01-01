# Writing a native tool

A tool describes a conversation with a host. Its entry is
`def driver(args: List[Bytes], machine: U64): Process`. The driver sees
the user arguments and a host identifier. Constructing a value has no
side effects. Only the `tool` entry adapter interprets these requests.
Use ordinary `build` for a program with a pure `main`.

[The example](examples/tool.jhl) echoes a line or reads a named file.
Its theorem checks how the program responds to a successful read. A
test can supply the same reply without opening any files.

```sh
out/jihoop tool -o out/echo-line -- lambda/examples/tool.jhl lambda/lib/process.jhl
printf 'one\ntwo\n' | out/echo-line
```

The host writes the two byte strings in `Done(status, output, error)`
to stdout and stderr and exits with the supplied status. With
`Request(op, name, payload, args, resume)`, the host performs one
operation and calls `resume(Reply(status, body))` once if it returns.
The compiler checks field layouts, tag order and the callback type
before emitting the process boundary. See [process.jhl](lib/process.jhl).

| Op | Service | Inputs | Successful reply |
|---|---|---|---|
| 1 | Read a regular file | name | contents |
| 2 | Read stdin to EOF | | remaining bytes |
| 3 | Create a new file | name, payload | empty |
| 4 | Run a native image | payload, args including program name | transfers control or exits with child status |
| 5, 13 | Write stdout or stderr | payload | empty |
| 6 | Read one line | | includes LF if present |
| 7 | Create a new directory | name | empty |
| 8 | Move to a new name | name, payload | empty |
| 9, 10 | Remove an empty directory or a file | name | empty |
| 11 | List a directory | name | NUL-separated names in host order |
| 12 | Locate this executable | | host path |
| 14 | Read exactly len(name) bytes | name | full message, status 1 on early EOF |

Statuses are 0 for success, 1 for missing input or line EOF, 2 for an
existing destination, 3 for other errors and 4 for unsupported requests.
Filter `.` and `..` before traversing a directory. Paths and arguments
must exclude NUL. Payloads can contain arbitrary bytes.

Run only tools you trust. A tool runs with the user's permissions.
Host code, file contents and operating system behavior are outside the
proof kernel. On Linux a low-level stream failure can terminate the tool
directly. Image execution requires Linux memfd and execveat support.
No heap collection takes place between requests that retain references
to earlier replies. Bound long conversations accordingly.
