# Compare an exported function with the compiler proof

[Theorem](../../proof/lamp_machine.jhl) · [Object readers](../../proof/object_text.jhl) · [Link tests](README.md)

The theorem takes the definition of `light` as source text. It also uses
the pure definition as the specification. Check that both are exactly the
declaration in the [example](../../examples/kernel/lamp.jhl). Then extract
`light` from the full program, including its imports, for each host.
The [fixture](compiled_lamp.jhl) compares the entire code section with
the independent instruction sequences used in the proof. Debug names
and other non-code sections can depend on the module path.

Run in a POSIX shell in a checkout with a freshly built compiler.

```sh
(
    set -eu
    export LC_ALL=C
    work=$(mktemp -d out/proof.XXXXXXXX)
    out/jihoop build --entry fixtureLamp -o "$work/inspect" -- \
        compiler/*.jhl lib/word.jhl proof/*.jhl tests/formats/compiled_lamp.jhl
    "$work/inspect" </dev/null >"$work/source"
    for src in examples/kernel/lamp.jhl proof/lamp_machine.jhl; do
        awk '/^def light\(/ { print; getline; print }' "$src" >"$work/actual"
        cmp "$work/source" "$work/actual"
    done
    for target in x86_64-linux aarch64-linux x86_64-windows aarch64-macos; do
        out/jihoop object --entry light --target "$target" \
            -o "$work/$target.o" examples/kernel/lamp.jhl
        "$work/inspect" "$target" <"$work/$target.o"
        echo "$target passed"
    done
    if "$work/inspect" x86_64-windows <"$work/aarch64-macos.o" 2>"$work/err"; then exit 1; fi
    grep -Fq 'unexpected lamp code' "$work/err"
)
```

The last check feeds an object for a different operating system and
architecture to the Windows reader. This must fail. The checks do not
invoke a cross-linker or execute a foreign object.
