# Native targets

`jihoop targets` lists the canonical spellings. Pass `--target` to
`build`, `stream` or `tool`. Omit it to use the current host.
`run` always uses the host. Cross-compiling only writes bytes. The
compiler supplies its own encoders, file headers, links and process code.

| Target | Image | Machine argument | Runtime |
|---|---|---:|---|
| `x86_64-linux` | static ELF64 | 62 | Linux system calls |
| `aarch64-linux` | static ELF64 | 183 | Linux system calls |
| `x86_64-windows` | PE32+ console | 0x8664 | Windows x64 system DLLs |
| `aarch64-macos` | Mach-O arm64 PIE | 0x100000c | dyld and libSystem |

The Linux aliases `x86_64` and `aarch64` retain their original meaning
on every host. `windows` selects Windows x64 and `macos` selects Apple
Silicon. The third optional parameter of `main` and second parameter of
`driver` identify the target of the running program.

```sh
out/jihoop build --target x86_64-windows -o out/compass.exe lambda/examples/modules/main.jhl
out/jihoop build --target aarch64-macos -o out/compass-mac lambda/examples/modules/main.jhl
out/jihoop tool --target x86_64-windows -o out/jihoop.exe -- lambda/compiler/*.jhl
out/jihoop tool --target aarch64-macos -o out/jihoop-mac -- lambda/compiler/*.jhl
```

The compiler uses only its input files, so it can compile itself for any
target. Keep explicit source lists in bytewise filename order (`LC_ALL=C`)
for reproducibility. On Windows use a sorted argument array in PowerShell.
All targets reject existing output paths.

## Host behavior

- Linux runs compiled programs using an anonymous file and `execveat`.
  The distribution kernel must allow executable memfd files. If this is
  disabled, use `build -o NEW` and run the result from an executable volume.
- Windows translates UTF-8 source paths and arguments to and from UTF-16.
  `run` uses a fresh temporary executable, `CreateProcessW` and inherited
  standard streams. Use argument arrays to retain empty arguments and spaces.
  Pipes carry bytes. Use forward slashes inside source imports.
- Apple Silicon executables target macOS 11 or newer. The emitter writes
  arm64 instructions, dyld bindings and an ad hoc signature covering the
  file pages. This signature provides local integrity, with no developer
  identity or notarization. macOS security policy still applies. `run` uses
  a private temporary executable and `posix_spawn`.
- On both desktop targets a failure to spawn or write an executable can
  reflect host policy. Try `build -o NEW` to inspect the image separately.
  A foreign binary needs its target environment to run.

For a source-level conversation with the adapter see [native tools](tool.md).
Machine-code proofs cover specific word operations. The PE loader, Mach-O
loader, OS services and code-signing implementation are outside their scope.
