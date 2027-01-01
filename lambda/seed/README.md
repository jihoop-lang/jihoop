# Bootstrapping Lambda with Jihoop 0.31

This small bridge is a trusted build input. Use it only on the compiler
sources in this repository. It accepts the first-order fragment the
compiler is written in, with records, lists, bytes, booleans, words,
conditionals, local bindings and direct calls.

The bridge translates that fragment to Jihoop 0.31 source. Each record
has a distinct host type. Direct tail calls reuse the current frame,
snapshotting the previous arguments first. The host runtime supplies
immutable byte operations and lists, reads standard input and arguments,
and writes the two byte streams returned by the compiler. The bridge
wraps stdin in a single unnamed `Source` for the compiler. Starting with
the second generation, the standalone executable can read the original
files supplied by the caller after `--` and create a fresh output with `-o`.

For a diagnostic build, run these commands from the repository root.
The [host adapter](sources.jhp) joins the compiler files in byte order
with one extra newline between files. The diagnostic build below also
appends a final newline, which does not affect the result.

~~~sh
./bootstrap/stage1
out/jihoop build --offline lambda/seed/main.jhp -o out/lambda-seed
(export LC_ALL=C; for f in lambda/compiler/*.jhl; do cat "$f"; echo; done) > out/lambda.jhl
out/lambda-seed out/lambda.jhl -o out/first.jhp
out/jihoop build --offline out/first.jhp -o out/first
out/first < out/lambda.jhl > out/second
chmod +x out/second
env -i PATH='' out/second -o out/third -- lambda/compiler/*.jhl
cmp out/second out/third
~~~

Only the first generation uses the translated file and
[runtime.jhp](runtime.jhp). The first compiler checks the original
Lambda declarations and emits a native ELF. Running that ELF on the
same source should reproduce its bytes. Agreement catches bootstrap
drift but cannot establish correctness of the compiler or the seed.
