# Calling several Jihoop functions

[Calling convention](../../docs/abi.md) · [한국어](../../docs/abi.ko.md) · [Compiler proof comparison](objects.md)

Run this check in a POSIX shell after bootstrapping. It links five generated
objects into each caller. [The caller](exports.c) replays a sequence,
passes a null pointer with zero length and tests 625 combinations of
Boolean inputs, including high bits. It covers all six argument registers
or their stack equivalents and the hidden return pointer on Windows.

```sh
(
    set -eu
    CC=${CC:-cc}
    CXX=${CXX:-c++}
    work=$(mktemp -d out/abi.XXXXXXXX)
    for name in light sample mix main sampleWithFourAdditionalArguments; do
        case "$name" in
            light|sample) entry=examples/kernel/lamp.jhl ;;
            *) entry=tests/entry-export.jhl ;;
        esac
        out/jihoop object --entry "$name" -o "$work/$name.o" "$entry"
        out/jihoop header --entry "$name" -o "$work/$name.h" "$entry"
    done
    "$CC" -std=c11 -O2 -I"$work" tests/formats/exports.c "$work"/*.o -o "$work/c.exe"
    "$work/c.exe"
    cp tests/formats/exports.c "$work/caller.cpp"
    "$CXX" -std=c++17 -O2 -I"$work" "$work/caller.cpp" "$work"/*.o -o "$work/cxx.exe"
    "$work/cxx.exe"
    echo "C and C++ calls passed"
)
```

Set `CC=cc` and `CXX=c++` or export the desired compiler names.
On Windows use Git Bash and the native x64 compiler pair `clang` and
`clang++`. All output goes under the new temporary directory.
