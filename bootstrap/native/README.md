# Native seed

Run `./bootstrap/native/stage1` from the checkout to build
`out/jihoop-lambda` on x86-64 or AArch64 Linux. The two seeds implement
the same pure language as the compiler sources. The one for the host
reads the sorted source files in an empty environment. The other allows
a native build on that architecture. No translator, old compiler, C
toolchain, assembler, linker, network or package installation is used.

[SOURCE](SOURCE) pins the last pre-transition input. The
[verification script](verify) uses that exact Git tree in a private
directory to rebuild both executables through the historical bridge.
It only needs local Git history and Linux utilities. The bridge belongs
to the provenance of this first pair of seeds. Reproducing their bytes
checks the build process and leaves the compiler's semantics and the
historical seed in the trust boundary.
