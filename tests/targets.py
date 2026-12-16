"""Execute programs and rebuild every compiler on each supported host."""

import gzip
import os
from pathlib import Path
import platform
import shutil
import tempfile

import docs
import optimizer
from run import CASES, COMPILER, FAILURES, invoke, verify_image


TARGETS = ("x86_64", "aarch64", "wasm32")
NATIVE = platform.machine()


def tool(env, name):
    path = shutil.which(os.environ.get(env, name))
    if not path and env not in os.environ and env.startswith("QEMU_"):
        path = shutil.which(f"out/{name}")
    if not path:
        raise SystemExit(f"Set {env} to the path of {name} for cross-target execution")
    return Path(path).absolute()


def runner(target, files=False):
    if target == NATIVE:
        return []
    if target == "wasm32":
        command = [tool("NODE", "node"), "--no-warnings", "scripts/wasi.cjs"]
        return command + (["--dir", "."] if files else [])
    return [tool("QEMU_" + target.upper(), "qemu-" + target)]


def verify(target, path):
    if target == "wasm32":
        image = path.read_bytes()
        assert image.startswith(b"\0asm\1\0\0\0") and b"wasi_snapshot_preview1" in image
        return image
    return verify_image(path, target)


def execute(tmp, target, opts, programs):
    program = tmp / f"program-{target}"
    engine = runner(target)
    large = tmp / "large.jp"
    large.write_text("fn main() -> i64 {\nvar x = 42\n" + "x += 1\n" * 1800 + "x - 1800\n}")
    layout = tmp / "layout.jp"
    layout.write_text('include "arch.jp"\nfn main() -> i64 { size_of(*u8) + arch() }')
    (tmp / "arch.jp").write_text("fn arch() -> i64 { 1 }")
    (tmp / "arch.aarch64.jp").write_text("fn arch() -> i64 { 2 }")
    (tmp / "arch.wasm32.jp").write_text("fn arch() -> i64 { 3 }")
    result = {"x86_64": 9, "aarch64": 10, "wasm32": 7}[target]
    tests = CASES + [(large, [], 42, ""), (layout, [], result, "")]
    tests.extend((path, [], 0, expected) for path, expected in programs.items())
    for path, args, status, output in tests:
        invoke(COMPILER, "build", *opts, path, "--target", target, "-o", program)
        verify(target, program)
        invoke(*engine, program, *args, status=status, output=output)
    print(f"{target} passed {len(tests)} runs including target layout and arithmetic")


def matrix(tmp, opts):
    images = {}
    for target in TARGETS:
        dest = tmp / f"jihoop-{target}"
        invoke(COMPILER, "build", *opts, "--target", target, "compiler/main.jp", "-o", dest)
        images[target] = verify(target, dest)
    # Cross-compile the SIMD code paths even on machines that cannot
    # execute these instructions. Compare the generated ELF bytes only.
    vector_images = {}
    if opts:
        for source in ("bench/kernels.jp", "bench/throughput.jp"):
            args = ("build", *opts, "--target", "x86_64", "-march=x86-64-v4", source)
            dest = tmp / "vector-image"
            invoke(COMPILER, *args, "-o", dest)
            vector_images[args] = verify("x86_64", dest)
    for host in TARGETS:
        if host != "wasm32" and not opts:
            seed = tmp / f"seed-{host}"
            seed.write_bytes(gzip.decompress(Path(f"bootstrap/jihoop-{host}-linux.gz").read_bytes()))
            seed.chmod(0o700)
            first = tmp / f"stage1-{host}"
            invoke(*runner(host), seed, "build", "compiler/main.jp", "-o", first)
            second = tmp / f"stage2-{host}"
            invoke(*runner(host), first, "build", "compiler/main.jp", "-o", second)
            assert verify(host, second) == images[host]
        command = [*runner(host, files=True), tmp / f"jihoop-{host}"]
        docs.check_reader(command, invoke)
        if host == "wasm32":
            invoke(*command, "doc", "--update", status=1, error="requires Linux")
        else:
            with tempfile.TemporaryDirectory(dir=tmp) as folder:
                docs.downloads(Path(folder), command[-1], invoke, runner(host))
        for library, program in (
            ("univalence", "cubical"), ("f2", "tactics"), ("hit", "hit"),
            ("families", "families"), ("algebra", "algebra"),
            ("torusgroup", "torusgroup"), ("topology", "topology"), ("abelianization", "eightgroup"),
            ("settrunc", "settrunc"), ("quotgroup", "quotient"), ("winding", "pathfields"),
            ("image", "firstiso"), ("modtwo", "modtwo"), ("yoneda", "yoneda"),
            ("kleisli", "monad"), ("rose", "rose"), ("inductive", "inductive"),
        ):
            invoke(*command, "check", f"lib/{library}.jp")
            sample = tmp / program
            invoke(*command, "build", *opts, f"tests/{program}.jp", "-o", sample)
            invoke(*runner(host), sample, status=42)
        # First build the host compiler with no explicit target.
        dest = tmp / f"rebuilt-{host}"
        for target in (host, *(t for t in TARGETS if t != host)):
            flags = [] if target == host else ["--target", target]
            invoke(*command, "build", *opts, "compiler/main.jp", *flags, "-o", dest)
            assert verify(target, dest) == images[target], (host, target)
        for args, expected in vector_images.items():
            invoke(*command, *args, "-o", dest)
            assert verify("x86_64", dest) == expected, (host, args)
        for path, msg in FAILURES.items():
            args = ["check", *opts, "--target", "x86_64", path]
            expected = invoke(COMPILER, *args, status=1, error=msg)
            result = invoke(*command, *args, status=1, error=msg)
            assert result.stderr == expected.stderr, (host, path)
        alias = tmp / f"alias-{host}.jp"
        alias.write_text("fn main() {}")
        invoke(*command, "build", alias, "-o", alias, status=1, error="replace an input")
        assert alias.read_text() == "fn main() {}"
        print(f"{host} reproduced all three compiler images and matched diagnostics")


def rejection(tmp):
    invoke(COMPILER, "check", "--target", "invalid", "a.jp", status=1, error="unknown target")
    invoke(COMPILER, "run", "--target", "wasm32", "a.jp", status=1, error="native Linux target")
    for expression, message in [
        ("syscall(1)", "syscall is unavailable on wasm32"),
        ("wasi_fd_write(1)", "wrong number of arguments"),
        ("comptime wasm_memory_grow(1)", "host calls are unavailable in comptime"),
    ]:
        source = tmp / "invalid.jp"
        source.write_text("fn main() { " + expression + " }")
        invoke(COMPILER, "check", "--target", "wasm32", source, status=1, error=message)


if __name__ == "__main__":
    for target in TARGETS:
        runner(target)
    with tempfile.TemporaryDirectory(dir="out") as folder:
        work = Path(os.path.relpath(folder))
        rejection(work)
        for options in [(), ("-O3",)]:
            print(f"Checking {options or 'default'} code generation")
            programs = optimizer.generated(work, bool(options))
            for target in TARGETS:
                execute(work, target, options, programs)
            matrix(work, options)
