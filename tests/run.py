"""Black-box tests for the native compiler. No toolchain on PATH is needed."""

from pathlib import Path
import os
import platform
import re
import struct
import subprocess
import sys
import tempfile

import arithmetic
import assembly
import cubical
import docs
import families
import hit
import incremental
import kernel
import modules
import native_os
import optimizer
import packages


COMPILER = Path(sys.argv[1]).resolve()
ENV = {**os.environ, "PATH": ""}
CASES = [
    ("examples/modules/switch.jhp", [], 0, "red\non\n"),
    ("examples/hello.jhp", [], 0, "Hello, jihoop!\n"),
    ("examples/hello.jhp", ["지후!"], 0, "Hello, 지후!\n"),
    ("examples/choice.jhp", [], 40, ""),
    ("examples/choice.jhp", ["x"], 42, ""),
    ("examples/choice.jhp", ["x", "y", "z"], 44, ""),
    ("examples/tree.jhp", [], 0, "42\n"),
    ("examples/modules/main.jhp", [], 0, "2 kB = 2000 bytes\n2 KiB = 2048 bytes\n"),
    ("tests/modules.jhp", [], 42, ""),
    ("tests/parameterized.jhp", [], 42, ""),
    ("examples/fibonacci.jhp", [], 0, "55 233\n"),
    ("examples/option.jhp", [], 0, "answer = 42\n"),
    ("examples/option.jhp", ["x"], 0, "answer = 43\n"),
    ("examples/result.jhp", [], 0, "the answer\ncannot divide by zero\nexpected a digit\n"),
    ("examples/univalence.jhp", [], 0, "Off\nfalse\n"),
    ("examples/univalence.jhp", ["on"], 0, "On\ntrue\n"),
    ("tests/kernel.jhp", [], 42, ""),
    ("tests/kernel.jhp", ["other"], 0, ""),
    ("tests/levels.jhp", [], 42, ""),
    ("tests/levels.jhp", ["other"], 0, ""),
    ("examples/tactics.jhp", [], 0, "red -> green -> amber -> red\n"),
    ("tests/branches.jhp", [], 42, ""),
    ("tests/context.jhp", [], 42, ""),
    ("tests/callback.jhp", [], 42, ""),
    ("tests/generic.jhp", [], 42, ""),
    ("tests/multi.jhp", [], 42, ""),
    ("tests/constructor_hints.jhp", [], 42, ""),
    ("tests/record_eval.jhp", [], 42, ""),
    ("tests/pipeline.jhp", [], 42, ""),
    ("tests/pipe_types.jhp", [], 42, ""),
    ("tests/forward.jhp", [], 42, ""),
    ("tests/loops.jhp", [], 42, ""),
    ("tests/unreachable.jhp", [], 42, ""),
    ("tests/unreachable.jhp", ["nine"], 52, ""),
    ("tests/integers.jhp", [], 42, ""),
    ("tests/records.jhp", [], 42, ""),
    ("tests/many_args.jhp", [], 42, ""),
    ("tests/arena.jhp", [], 42, ""),
    ("tests/nested.jhp", [], 42, ""),
    ("tests/tail.jhp", [], 42, ""),
    ("tests/effects.jhp", [], 42, ""),
    ("tests/pointers.jhp", [], 42, ""),
]
FAILURES = {
    "tests/modules_bad.jhp": "private module name helper (tests/modules/left.jhp)",
    "tests/levels_bad.jhp": "universe argument 2 (Type.{v} != Type.{u})",
    "tests/missing.jhp": ":4:5: error: non-exhaustive match, missing None",
    "tests/recursive.jhp": "recursive value needs a pointer to Expr",
    "tests/duplicate.jhp": "duplicate field or parameter a",
    "tests/comptime_budget.jhp": "comptime budget exceeded",
    "tests/comptime_depth.jhp": "comptime call depth exceeded",
    "tests/comptime_syscall.jhp": "syscall is unavailable in comptime",
    "tests/rose_bad.jhp": "nested parameter must occur as a whole field",
    "tests/kernel_bad.jhp": "first difference at branch Second (true != false)",
    "tests/tactics_bad.jhp": "b : Bool = false\n  goal: Path(Bool, false, true)",
}
INVALID = [
    ("fn f(b: bool) -> u8 { if b { 0 } else { 256 } }\nfn main() {}", "expected u8, found i64"),
    ("fn f(b: bool) -> u8 { if b { 256 } else { 0 } }\nfn main() {}", "expected u8, found i64"),
    ("fn f(b: bool, n: i64) -> u8 { if b { 1 } else { n } }\nfn main() {}", "expected u8, found i64"),
    ("fn true() {}\nfn main() {}", "reserved word"),
    ("fn main() { let return = 1 }", "reserved word"),
    ("fn syscall() {}\nfn main() {}", "cannot redefine builtin"),
    ("fn f(x: i64, comptime g: fn(i64) -> i64) -> i64 { g(x) }\nfn main() { f(1) }",
     "missing comptime function"),
    ("fn f(x: i64, comptime g: fn(i64) -> i64) -> i64 { g(x) }\nfn main() { f(1, missing) }",
     "expected a concrete function"),
    ("fn id(b: bool) -> bool { b }\nfn f(x: i64, comptime g: fn(i64) -> i64) -> i64 { g(x) }\n"
     "fn main() { f(1, id) }", "expected i64, found bool"),
    ("fn stop() {}\nfn f(x: i64, comptime g: fn(i64) -> i64) -> i64 { g(x) }\n"
     "fn main() { f(1, stop) }", "wrong number of callback parameters"),
    ("const X = Y\nconst Y = X\nfn main() {}", "cycle evaluating constant"),
    ("fn f() -> i64 { comptime f() }\nfn main() {}", "cycle evaluating function"),
    ("type Opt(T) = N | S(T)\nfn main() { let n = N }", "qualify this constructor"),
    ("type Opt(T) = N | S(T)\nfn main() { let n: Opt(i64) = S(true) }", "expected i64, found bool"),
    ("type Opt(T) = N | S(T)\nfn main() { let n = comptime S(1 as *u8) }", "without an address"),
    ("fn f(comptime T: type, x: T, y: T) -> T { x }\nfn main() { f(1, false) }", "found bool"),
    ("fn f(comptime T: type) -> T { zeroed(T) }\nfn main() { f() }", "cannot infer type argument"),
    ("type V(A,A) = Both(A,A)\nfn main() {}", "duplicate type parameter A"),
    ("fn f(comptime T: type, comptime T: type) {}\nfn main() {}", "duplicate type parameter T"),
    ("fn f(comptime T: type, T: i64) {}\nfn main() {}", "duplicate parameter T"),
    ("struct P(A,B) { x:A, y:B }\nfn main() { zeroed(P(i64)) }", "too few type arguments for P"),
    ("type V(A,B) = One(A)\nfn main() { zeroed(V(i64,u8,bool)) }", "too many type arguments for V"),
    ("type V(A,B) = One(A)\nfn main() { One(42) }", "cannot infer B"),
    ("type V(A,B) = One(A)\nfn main() { let v: V(bool,i64) = One(42) }", "expected bool, found i64"),
    ("type V(A,B) = Both(A,B)\nfn f(comptime T:type, v:V(T,T)) {}\n"
     "fn main() { f(Both(1,true)) }", "expected V(i64, i64), found V(i64, bool)"),
    ("fn f(comptime A:type, comptime B:type, x:A) -> B { zeroed(B) }\n"
     "fn main() { f(2) }", "cannot infer type argument B"),
    ("fn f(comptime A:type, x:A) {}\nfn main() { f(i64, u8, 4) }", "too many explicit type arguments"),
    ('import "@std/option.jhp" *\nfn neg(b:bool) -> bool { !b }\n'
     'fn main() { Some(42) |> map(neg) }', "expected i64, found bool"),
    ('import "@std/option.jhp" *\nfn neg(b:bool) -> bool { !b }\n'
     'fn main() { map(bool, u8, Some(true), neg) }', "expected u8, found bool"),
    ('import "@std/result.jhp" *\nfn main() { comptime Result(i64, *u8).Ok(1) }', "without an address"),
    ('import "@std/result.jhp" *\nfn even(n:i64)->bool { n%2 == 0 }\n'
     'fn main() { let r = Ok(42) |> map_ok(even) }', "cannot infer E"),
    ('import "@std/option.jhp" *\nfn id(comptime T:type,x:Option(T))->Option(T){x}\n'
     'fn main() { let n: Option(u8) = Some(42) |> id }', "expected Option(u8), found Option(i64)"),
    ('import "@std/option.jhp" *\nfn id(comptime T:type,x:Option(T))->Option(T){x}\n'
     'fn main() { let n: Option(u8) = id(Some(42)) }', "expected Option(u8), found Option(i64)"),
    ("struct S { n:i64 }\nfn main() { let s = zeroed(S); s.n = 1 }", "writable place"),
    ("struct S { n:i64 }\nfn main() { comptime { var s = zeroed(S); let p = &s.n; 1 } }",
     "pointer operations"),
    ("struct S { n:u8 }\nfn main() { comptime { let p = 1 as *S; p.n } }", "pointer operations"),
    ("fn main() { let x = 1 |> missing }", "expected a function after |>"),

    ("fn main() -> i64 { true }", "expected i64, found bool"),
    ("fn main() { let x = 0; x = 1 }", "writable place"),
    ("fn main() { let x = 1; let p = &x }", "writable place"),
    ("fn main() { var x: u8 = 256 }", "expected u8, found i64"),
    ("fn main() { return 42 }", "expected (), found i64"),
    ("fn main(x: bool) {}", "main takes"),
    ("fn f() {}", "missing main"),
    ("fn main() { 0x10000000000000000 }", "does not fit"),
    ("fn main() { 9223372036854775808 }", "does not fit"),
    ("fn main() { -9223372036854775809 }", "does not fit"),
    ("fn main() { comptime (-9223372036854775808 / -1) }", "division overflow"),
    ("fn main() { 0b120 }", "invalid digit"),
    ("fn main() { let x = false || 1 }", "expected bool"),
    ("fn main(argc: i64) { comptime argc }", "unknown name argc"),
    ("fn main() { comptime (42 / 0) }", "division by zero"),
    ("fn main() { comptime { var x = 2; *(&x) } }", "pointer operations"),
    ("fn main() { let x = foo(42) }", "unknown name foo"),
    ("fn main() { continue }", "outside a loop"),
    ("fn main() { let x = 1", "unclosed brace"),
    ('fn main() { "oops }', "unterminated literal"),
    ("fn main() { /* never closed", "unterminated block comment"),
    ("type T = A | B\nfn main() { match A { A => 1, A => 2 } }", "duplicate pattern"),
    ("type T = A | B\nfn main() { match A { A => 1, B => true } }", "found bool"),
    ("type T = A | B\nfn main() { match A { _ => 1, B => 2 } }", "unreachable match arm"),
    ("type T = A(i64)\nfn main() { A(false) }", "found bool"),
    ("type T = A(i64, i64)\nfn main() { match A(1, 2) { A(x, x) => x } }", "duplicate binding"),
]


def invoke(*args, status=0, output="", error=None, stdin=None, env=ENV, cwd=None, timeout=15):
    proc = subprocess.run(args, input=stdin, capture_output=True, env=env, cwd=cwd, timeout=timeout)
    ok = proc.returncode == status
    if output is not None:
        ok &= proc.stdout == output.encode()
    if error is None:
        ok &= not proc.stderr
    else:
        ok &= error.encode() in proc.stderr
    if not ok:
        raise AssertionError(
            f"{args} expected exit {status}, stdout {output!r}, error {error!r}\n"
            f"got {proc.returncode}, {proc.stdout[:512]!r}, {proc.stderr[:1024]!r}"
        )
    return proc


def verify_image(path, machine=platform.machine()):
    image = path.read_bytes()
    assert image[:7] == b"\x7fELF\x02\x01\x01"
    assert struct.unpack_from("<HH", image, 16) == (2, {"x86_64": 62, "aarch64": 183}[machine])
    entry, offset = struct.unpack_from("<QQ", image, 24)
    step, count = struct.unpack_from("<HH", image, 54)
    segments = [struct.unpack_from("<IIQQQQQQ", image, offset + i * step) for i in range(count)]
    assert [(s[0], s[1]) for s in segments] == [(1, 4), (1, 5), (0x6474E551, 6)]
    assert entry == segments[1][3]
    for _, _, pos, addr, _, size, mem, align in segments:
        assert pos + size <= len(image) and size == mem
        assert pos % align == addr % align
    return image


def positive(tmp):
    binary = tmp / "program with spaces"
    for path, args, status, output in CASES:
        invoke(COMPILER, "check", path)
        invoke(COMPILER, "build", path, "-o", binary)
        verify_image(binary)
        invoke(binary, *args, status=status, output=output)
        invoke(COMPILER, "run", path, "--", *args, status=status, output=output)
    ir = invoke(COMPILER, "emit-core", "examples/choice.jhp", output=None).stdout
    assert b"const 40\n" in ir and ir.count(b"call score ") == 1
    ir = invoke(COMPILER, "emit-core", "examples/option.jhp", output=None).stdout
    assert b"const 42\n" in ir and b"double" not in ir
    assert ir.count(b"fn value_or[i64]") == ir.count(b"fn value_or[*u8]") == 1
    ir = invoke(COMPILER, "emit-core", "tests/callback.jhp", output=None).stdout
    assert b"fn map[i64, i64, twice] (2 words)" in ir and b"call twice " in ir
    assert b"fn map[i64, i64, inc] (2 words)" in ir and b"call inc " in ir
    ir = invoke(COMPILER, "emit-core", "tests/multi.jhp", output=None).stdout
    for types in (b"i64, bool", b"bool, i64"):
        assert ir.count(b"fn pair[" + types + b"]") == 1
    assert ir.count(b"fn map[i64, bool, even] (2 words)") == 1
    assert b"fn map_err[bool, Issue, u8, issue_code]" in ir
    source = tmp / "fold.jhp"
    source.write_text("fn double(x: i64) -> i64 { x * 2 }\nfn main() -> i64 { comptime double(21) }")
    ir = invoke(COMPILER, "emit-core", source, output=None).stdout
    assert b"double" not in ir and b"const 42\n" in ir
    invoke(COMPILER, "run", source, status=42)
    print(f"{len(CASES)} native and in-memory runs, constant evaluation and dead code passed")


def tokens(tmp):
    source = tmp / "tokens.jhp"
    # Include a seven-byte name and two longer names with the same prefix.
    source.write_bytes(
        b'fn main() -> i64 {\r\n\tlet prefix7 = 20 // }\r\n'
        b'let prefix7A = 21; let prefix7B = 22; let s = ")}"\n'
        b"if (prefix7A << 1) >= 42 && s[0] == ')' { prefix7 + prefix7B } else { 0 }\n}"
    )
    for flags in ((), ("-O3",)):
        invoke(COMPILER, "run", *flags, source, status=42)
    source.write_text('import "@std/io.jhp" *\nfn main() { print(`first\\n\n"second"`) }')
    invoke(COMPILER, "run", source, output='first\\n\n"second"')
    source.write_text("fn main() -> i64 { `abc\n*`[4] as i64 }")
    invoke(COMPILER, "run", source, status=42)
    source.write_text("fn main() -> i64 { let s = `one\ntwo` 42 }")
    invoke(COMPILER, "check", source, status=1, error=":2:6: error: expected newline")
    source.write_text("fn main() { let s = `missing\n}")
    invoke(COMPILER, "check", source, status=1, error=":1:21: error: unterminated raw string")
    for keyword in ("fn type struct const include import pub comptime let var return if else match "
                    "while break continue as true false null asm").split():
        source.write_bytes(f"fn main() {{\r\n\tlet {keyword} = 1\r\n}}".encode())
        invoke(COMPILER, "check", source, status=1,
               error=f":2:6: error: reserved word cannot be a name: {keyword}")
    print("short and long token spellings, reserved names and source locations passed")


def source_paths(tmp):
    help_text = invoke(COMPILER, "--help", output=None).stdout
    assert b"SOURCE.jhp" in help_text and b"SOURCE.jp" not in help_text
    # A new project and a pinned library can use the same stem. Select
    # siblings with the requested extension and leave the root path exact.
    host = platform.machine()
    source = tmp / "entry.jhp"
    source.write_text('include "part.one.jhp"\ninclude "part.one.jp"\n'
                      'fn main() -> i64 { current() + previous() }')
    (tmp / f"entry.{host}.jhp").write_text("fn main() {}")
    for ext, name, value in [("jhp", "current", 40), ("jp", "previous", 2)]:
        (tmp / f"part.one.{ext}").write_text(f"fn {name}() -> i64 {{ 0 }}")
        (tmp / f"part.one.{host}.{ext}").write_text(f"fn {name}() -> i64 {{ {value} }}")
    invoke(COMPILER, "run", source, status=42)


def check_libraries(tmp):
    for src in ["lib/std/option.jhp", "examples/packages/arithmetic/double.jhp"]:
        invoke(COMPILER, "check", "--lib", "--offline", src)
        invoke(COMPILER, "check", src, status=1, error="missing main function")
    src = tmp / "standalone.jhp"
    src.write_text("fn main(x: bool) {}")
    invoke(COMPILER, "check", "--lib", src, status=1, error="main takes")
    src.write_bytes(b"fn f() -> i64 {\r\n\ttrue\r\n}\r\n")
    invoke(COMPILER, "check", "--lib", src, status=1,
           error=":2:2: error: expected i64, found bool\n  | \ttrue\n  | \t^\n")
    src.write_text("const X = 10 / (2 - 2)")
    invoke(COMPILER, "check", "--lib", src, status=1,
           error=":1:14: error: division by zero in comptime\n  | const X = 10 / (2 - 2)\n  |              ^")
    for text, width in [("지후", 4), ("你好", 4), ("e\u0301", 1), ("🐇", 2)]:
        prefix = f'fn f() {{ let s = "{text}"; '
        src.write_text(prefix + "missing }")
        diagnostic = invoke(COMPILER, "check", "--lib", src, status=1,
                            error=f":1:{len(prefix.encode()) + 1}: error: unknown name missing")
        assert diagnostic.stderr.splitlines()[-1] == b"  | " + b" " * (len(prefix) - len(text) + width) + b"^"
    src.write_text("fn f() { " + " " * 256 + "missing" + " " * 256 + "}")
    msg = invoke(COMPILER, "check", "--lib", src, status=1, error="unknown name missing").stderr
    assert len(msg) < 512 and b"  | ..." in msg and msg.endswith(b"^\n")
    for cmd in ["build", "run", "emit-core"]:
        invoke(COMPILER, cmd, "--lib", src, status=2, error="usage:")
    invoke(COMPILER, "check", "--lib", "--lib", src, status=2, error="usage:")
    src.write_text("type V = Pair(i64, i64)\nfn main() -> i64 { match Pair(20\n22,) { Pair(x\ny,) => x+y } }")
    invoke(COMPILER, "run", src, status=42)
    print("Library checks, source excerpts, error locations and constructor separators passed")


def documentation(tmp):
    fence = chr(96) * 3
    def snippets(path, mode=r"(?: run| check)?"):
        source = Path(path).read_text(encoding="utf-8")
        return re.findall(fence + "jihoop" + mode + r"\n(.*?)" + fence, source, re.S)

    assert snippets("README.md") == [Path("examples/option.jhp").read_text()]
    examples = snippets("docs/language.md")
    results = [42, 45, 42, 42, 42, 42, 42, 42]
    assert len(examples) == len(results)
    source = tmp / "demo.jhp"
    for code, result in zip(examples, results):
        source.write_text(code)
        invoke(COMPILER, "run", source, output=f"{result}\n")
    for language in ("", "ko/"):
        page = f"docs/{language}modules.md"
        program, switch = snippets(page, " run")
        source.write_text(program)
        invoke(COMPILER, "run", source, output="42\n")
        assert switch == Path("examples/modules/switch.jhp").read_text()
        source.write_text(switch)
        invoke(COMPILER, "run", source, output="red\non\n")
        proofs = snippets(page, " check")
        assert len(proofs) == 2
        for proof in proofs:
            source.write_text(proof)
            invoke(COMPILER, "check", source)
    first, proof, final = snippets("docs/start.md")
    source.write_text(first)
    invoke(COMPILER, "run", source, output="green\n")
    source.write_text(proof)
    invoke(COMPILER, "check", source)
    source.write_text(final)
    invoke(COMPILER, "run", source, output="red -> green -> amber -> red\n")
    reference, = snippets("docs/api.md")
    source.write_text(reference)
    invoke(COMPILER, "run", source, output="yes\n")
    for page in ("kernel", "cubical", "tactics", "hit", "families", "nested", "inductive"):
        proofs = snippets(f"docs/{page}.md", " check")
        assert proofs and proofs == snippets(f"docs/ko/{page}.md", " check"), page
        for proof in proofs:
            source.write_text(proof)
            invoke(COMPILER, "check", "--offline", source)
    print("README, tutorial, language guide, API and kernel proofs passed")


def negative(tmp):
    dest = tmp / "preserved"
    dest.write_bytes(b"preserve me")
    source = tmp / "bad.jhp"
    for path, text in FAILURES.items():
        for cmd in (("check", path), ("build", path, "-o", dest)):
            invoke(COMPILER, *cmd, status=1, error=text)
    for src, text in INVALID:
        source.write_text(src)
        invoke(COMPILER, "check", source, status=1, error=text)
    assert dest.read_bytes() == b"preserve me"
    source.write_text("fn main() {}")
    alias = tmp / "alias.jhp"
    os.link(source, alias)
    invoke(COMPILER, "build", source, "-o", alias, status=1, error="replace an input")
    assert source.read_text() == "fn main() {}"
    source.write_text('include "bad.jhp"\nfn main() {}')
    invoke(COMPILER, "check", source, status=1, error="cyclic")
    source.write_text('include "part.jhp"\nfn main() {}')
    (tmp / "part.jhp").write_text("fn f() -> i64 { false }")
    invoke(COMPILER, "check", source, status=1, error="part.jhp:1:")
    invoke(COMPILER, "check", tmp / "missing.jhp", status=1, error="missing.jhp: cannot open source")
    for args in ((), ("check",), ("oops", "file"), ("run", "file", "bad"), ("build", "file")):
        invoke(COMPILER, *args, status=2, error="usage:")
    for args in (("repl",), ("-c", "1"), ("demo.jhps",), ("run", "demo.jhps"), ("check", "demo.jhps")):
        invoke(COMPILER, *args, status=1, error="jihoop-script")
    print(f"{len(INVALID) + len(FAILURES)} rejected programs, file handling and CLI passed")


def self_host(tmp):
    # Give the rebuilt compiler the installed layout for @std in examples.
    (tmp / "bin").mkdir()
    (tmp / "lib").symlink_to(Path("lib").resolve(), target_is_directory=True)
    first, second = tmp / "first", tmp / "bin/second"
    invoke(COMPILER, "build", "compiler/main.jhp", "-o", first)
    invoke(first, "build", "compiler/main.jhp", "-o", second)
    assert verify_image(first) == verify_image(second)
    for path, error in FAILURES.items():
        one = invoke(COMPILER, "check", path, status=1, error=error)
        two = invoke(second, "check", path, status=1, error=error)
        assert one.stderr == two.stderr
    for path in sorted({case[0] for case in CASES}):
        a, b = tmp / "a", tmp / "b"
        invoke(COMPILER, "build", path, "-o", a)
        invoke(second, "build", path, "-o", b)
        assert a.read_bytes() == b.read_bytes(), path
    print("self-hosted compiler, example binaries and diagnostics reproduce with PATH empty")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir="out") as folder:
        root = Path(folder)
        positive(root)
        tokens(root)
        source_paths(root)
        assembly.rejection(root, COMPILER, invoke)
        for opts in ((), ("-O3",)):
            assembly.native(root, COMPILER, invoke, verify_image, platform.machine(), [], opts)
            native_os.native(root, COMPILER, invoke, platform.machine(), [], opts)
        check_libraries(root)
        docs.run(root, COMPILER, invoke)
        packages.run(root, COMPILER, invoke)
        modules.run(root, COMPILER, invoke)
        incremental.run(root, COMPILER, invoke)
        documentation(root)
        source = root / "arithmetic.jhp"
        expected = arithmetic.program(source)
        invoke(COMPILER, "run", source, output=expected)
        print(f"{len(expected.splitlines()) // 2} integer results agree at compile time and runtime with Python")
        negative(root)
        cubical.run(root, COMPILER, invoke)
        kernel.run(root, COMPILER, invoke)
        hit.run(root, COMPILER, invoke)
        families.run(root, COMPILER, invoke)
        self_host(root)
        optimizer.optimize(root, COMPILER, invoke, CASES)
