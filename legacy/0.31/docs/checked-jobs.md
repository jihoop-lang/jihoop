# Checked jobs on Jihoox

Use the same Jihoop source to launch a program on a development machine
and in the guest. [timed.jihoop](../examples/checked/timed.jihoop) forwards
its child’s arguments, output, errors and low eight exit bits. It also
reports elapsed time on stderr and stops waiting after five seconds.

```sh
jihoop build --offline examples/checked/timed.jihoop -o timed
./timed ./out/jihoop --version
jihoop build --offline --target jihoox examples/checked/timed.jihoop -o timed.jx
```

In Jihoox, copy the JX64 executable into the guest and run
`:run /timed.jx -- /hello "Ada Lovelace"`. The boot greeting accepts an
argument and exits with 42. Jobs that need a wider grant, such as the
compiler itself, require a launcher built with the corresponding services.

## Choose the smallest service set

The checker follows calls across modules. Checking, building and replaying
a proof about a job leave its child unstarted. Only running the entry
action can launch it.

```jihoop check --checked
def greet(name : String) : TaskResult ! {Files, Clock, Tasks} {
    captureTask("/hello", [name], "", 3000)
}
```

| Operation | Result | Required effects |
| --- | --- | --- |
| `jxCurrentServices()` | `Option(u32)` | `IO` |
| `jxRequiredServices(name)` | `Option(u32)` | `Files` |
| `monotonicNanos()`, `unixNanos()` | `Option(u64)` | `Clock` |
| `sleepMillis(ms)` | `Bool` | `Clock` |
| `captureTask(program, args, input, ms)` | `TaskResult` | `Files`, `Clock`, `Tasks` |

Jihoop infers the JX64 request from the declared effects of `main`.
`IO` requests console (1), `Files` files (2), `Clock` clock (4) and
`Tasks` tasks (16). No checked operation requests threads (8).
The example launcher uses all four effects, for a mask of 23.
Use `--services console,files` for a greeting that also accepts
file-backed redirection. With an explicit grant, `IO` needs console or
files. A missing grant fails at check or build time.

`jxRequiredServices` uses the JX64 loader’s image validation, including
the segment extents, entry and service bits. It returns `none` for an
unreadable, malformed or oversized file. The 16 MiB file limit also
applies here. The result describes the bytes read at that instant.
Jihoox validates the image again at launch and refuses any service
outside the parent grant.

Clock calls return `none` when a reading is unavailable. Use monotonic
time for intervals. A sleep needs an unsigned delay of at most
2,147,483,647 milliseconds and reports success as a Boolean. Clocks
and child jobs require a native target.

## Compare services by name

[`std.checked.jihoox`](../lib/std/checked/jihoox.jhp) represents a set of
five services with the `Services` type. Constructing a value grants no
authority.

```jihoop run --checked
import std.checked.jihoox as jx

def main() : Unit ! IO {
    let launcher = jx.named([jx.console, jx.files, jx.tasks])
    let child = jx.named([jx.console, jx.files])
    println(jx.includes(child, child))
    println(jx.canLaunch(child, child))
    println(jx.canLaunch(launcher, child))
}
```

The output is `true`, `false`, `true`. The first check tests the subset
relation. `canLaunch` also checks that the parent has both `files` and
`tasks`. The [proof module](../lib/std/checked/jihoox_laws.jhp) exports
`launchInherited` for reasoning about chains of launches.

- `jx.current()` reads the running process's actual grant as
  `Option(Services)`. Like argument access, it needs `IO`. Outside Jihoox
  it returns `none` and makes no assumptions about host permissions.
- `jx.requested(name)` needs `Files` to read an executable's request.
  Replacing or removing the file leaves the live grant unchanged.
- Use `jx.has(grant, jx.threads)` to test one service, `jx.mask(grant)`
  to read the ABI word and `jx.decode(word)` to reject reserved bits
  with `none`. An empty set (`0u32`) is a valid grant.

## Handle each outcome

```jihoop check --checked
def summary(result : TaskResult) : String =
    match result {
        taskExited(code, taskStreams(out, err)) => showUInt(code as u64) ++ "\n" ++ out ++ err
        taskTimedOut => "timeout"
        taskSignaled(signal) => "signal " ++ showUInt(signal as u64)
        taskError(_) => "could not start or capture the program"
    }
```

* `program` is an explicit path. There is no shell, path search or
  inherited environment. Each list element is one argument. Spaces,
  empty arguments and UTF-8 survive the trip. A NUL in a path or argument
  rejects the request.
* The path and at most 63 arguments share one 4096-byte launch page.
  Subtract 64 bytes for the record, 16 per argument and one trailing
  zero per word including the path. The host uses the guest limit.
* `input` supplies stdin, including immediate EOF for `""`. It may
  contain NUL. Input, stdout and stderr are each limited to 1 MiB.
  Output is checked after exit. A large child can use more scratch space
  while running. Oversized output returns `taskError` without truncation.
* Use a timeout from 1 to 2,147,483,647 milliseconds. A nonzero child
  status is still `taskExited`. A timeout cancels and reaps the child.
  A failed launch or capture carries a signed host error. Jihoox uses
  `-13` for a denied grant.
* On a desktop, choose a trusted program. Effect checking describes the
  launcher's operations. Its child runs with the host user's permissions.
