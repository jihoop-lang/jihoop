# Native seed

Run `./bootstrap/native/stage1` from the checkout to build
`out/jihoop` on x86-64 or AArch64 Linux. The two seeds implement
the same pure language as the compiler sources. The one for the host
compiles the sorted sources to a temporary compiler, which builds the
command line as a native tool. Both steps run in an empty environment.
Use `out/jihoop --help` and `out/jihoop run lambda/examples/modules/main.jhl`.
No translator, old compiler, C
toolchain, assembler, linker, network or package installation is used.

[SOURCE](SOURCE) pins the last pre-transition input. The
[verification script](verify) uses that exact Git tree in a private
directory to rebuild both executables through the historical bridge.
It only needs local Git history and Linux utilities. The bridge belongs
to the provenance of this first pair of seeds. Reproducing their bytes
checks the build process and leaves the compiler's semantics and the
historical seed in the trust boundary.
