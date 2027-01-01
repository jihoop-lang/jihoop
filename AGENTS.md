# Working on Jihoop

Read the [README](README.md), check `git status` and preserve local edits.

- Keep the compiler buildable from the bundled seed. On Linux x86-64 or
  ARM64 and macOS on Apple Silicon, run `./bootstrap/stage1` when needed
  and use `out/jihoop` here. For Windows x64 use `.\bootstrap\stage1.ps1`
  and `.\out\jihoop.exe`.
- For typing changes, check accepted and rejected programs. For proof
  changes, check the expected goals and failure cases. Test an affected
  consumer when changing the language, library or tools.

Use `out/jihoop test --groups` and select focused cases. For module scope,
run `out/jihoop test module`.
Leave stage comparisons, seed reproduction and packaging to release CI.
Push only when authorized. Monitor remote jobs only on request.

Use the relevant section of [AGENTS-full.md](AGENTS-full.md) for
[compiler and libraries](AGENTS-full.md#compiler-and-libraries),
[proof checking](AGENTS-full.md#proof-checking),
[focused checks](AGENTS-full.md#focused-checks),
[shared tools](AGENTS-full.md#shared-tools)
or [tests and CI](AGENTS-full.md#tests-and-ci).
