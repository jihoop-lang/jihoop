# Windows x64

[한국어](windows.ko.md) · [All targets](targets.md) · [Native tools](tool.md)

Jihoop emits PE32+ console executables and Microsoft x64 COFF objects.
The compiler is itself a native Windows tool. It uses Win32 directly,
so compiling and running Jihoop programs needs no C compiler or SDK.

## Build and run

Place Jihoop 0.32 in `out\jihoop.exe` and run these commands in
PowerShell from the checkout root. The compiler follows the imports
in the [module example](../examples/modules/main.jhl) automatically.

```powershell
.\out\jihoop.exe check examples/modules/main.jhl
.\out\jihoop.exe prove examples/closure.jhl
.\out\jihoop.exe run examples/closure.jhl
.\out\jihoop.exe build -o out/closure.exe examples/closure.jhl
.\out\closure.exe
.\out\jihoop.exe build selfhost -o out/jihoop-next.exe
```

The [closure example](../examples/closure.jhl) prints `42`. The last command
builds Jihoop itself from the [compiler sources](../compiler/).
Use a new filename for each output. Prefer
`-o` for binaries because some shells decode and re-encode redirected
output as text. Use `--` before arguments for a program launched by
`run`.

## Cross-build and check the files

In a POSIX shell on another [supported host](targets.md), select
`x86_64-windows`. The aliases `windows` and `x86_64-pc-windows-msvc`
select the same target.

```sh
out/jihoop build --target x86_64-windows -o out/hello-win.exe examples/closure.jhl
out/jihoop build selfhost --target x86_64-windows -o out/jihoop.exe
out/jihoop object --target x86_64-windows -o out/abi-win.obj tests/formats/windows_abi.jhl
out/jihoop build -o out/check-windows -- compiler/common.jhl tests/formats/windows.jhl
out/check-windows < out/hello-win.exe
out/check-windows < out/jihoop.exe
out/check-windows < out/abi-win.obj
```

Build the [host-side checker](../tests/formats/windows.jhl) with an explicit
source list after `--`. It checks the PE headers, imports and section
permissions, or the COFF section and symbol table. Success is silent.
Copy `out/jihoop.exe` into the same checkout on Windows for the native
checks above.

## Process boundary

- The machine ID is `0x8664`. Programs receive the arguments after their executable name.
  Windows uses the low 32 bits of an exit status.
- Arguments and paths use UTF-8 in Jihoop and UTF-16 at the Win32
  boundary. Embedded NULs and malformed names are rejected. Windows
  filename restrictions and path length limits still apply.
- Files and redirected handles carry raw bytes. Ordinary console input
  and UTF-8 output use the wide console APIs. End console input with
  Ctrl+Z on its own line. Use redirection for byte protocols, including
  byte streams and the exact reads described in [Native tools](tool.md).
- `run` and tool request 4 create a new temporary executable, call
  `CreateProcessW` directly with inherited standard handles, wait for
  the child and return its status. The host attempts to delete the
  temporary file on completion. Interruption can leave a `jhl-*.exe`
  file behind. If the temporary directory blocks execution, use
  `build -o` in an appropriate directory and launch the result there.
- Request 4 takes the program name as the first argument. That name
  cannot contain a double quote. The remaining arguments may contain
  quotes, spaces and trailing backslashes. The complete quoted command
  line must fit in 32,767 UTF-16 code units including the terminator.

## Calling a COFF object from C

See [named exports and headers](abi.md). The example below uses the default `main` entry.

`object` exports one function named `jihoop_main`. The object contains
position-independent code and a private table of function offsets in a
single executable, read-only section. It has no undefined symbols or
runtime initialization. The compiler rejects code that needs the
process adapter or heap.

| Jihoop entry | Microsoft x64 C interface |
|---|---|
| Zero to six `U64` or `Bool` arguments | One `uint64_t` per argument |
| Leading `Bytes` and up to four `U64` or `Bool` arguments | `const unsigned char *`, `uint64_t` length, then the words |
| `U64` or `Bool` result | `uint64_t` in RAX |
| Two-field record of `U64` or `Bool` | A C struct of two `uint64_t` fields in source order. A Boolean occupies a full word with value 0 or 1 |

Keep the input readable and unchanged until the call returns. A null
pointer is valid for zero length. The C compiler supplies the hidden
return pointer for a 16-byte struct in RCX. This shifts the first three
ordinary machine arguments to RDX, R8 and R9. Later arguments follow
the 32-byte home area on the stack. The wrapper stores both fields
and returns the pointer in RAX. Use the normal C declaration, with
`extern "C"` in C++.

The [C caller](../tests/formats/windows_abi.c) checks the pointer,
length, stack arguments and struct result of a [Jihoop function](../tests/formats/windows_abi.jhl).
Run this in an x64 Visual Studio Developer Command Prompt.

```bat
out\jihoop.exe object -o out\sample.obj tests\formats\windows_abi.jhl
cl /nologo /O2 /std:c11 /Foout\caller.obj /Feout\caller.exe tests\formats\windows_abi.c out\sample.obj
out\caller.exe
echo %ERRORLEVEL%
```

The caller exits with 0 on success. The boundary supports ordinary
calls and returns. Generated code has no Windows exception unwind
metadata. Keep exceptions outside the Jihoop call. This target emits
user-mode programs and freestanding objects for x64. Windows drivers,
DLL exports, 32-bit Windows and Windows on Arm are outside this ABI.
