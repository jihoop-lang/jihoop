"""Execute programs and rebuild every compiler on each supported host."""

import os
from pathlib import Path
import platform
import resource
import shutil
import signal
import subprocess
import tempfile

import assembly
import docs
import incremental
import native_os
import optimizer
import packages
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
    if target != "wasm32":
        assembly.native(tmp, COMPILER, invoke, verify_image, target, engine, opts)
        native_os.native(tmp, COMPILER, invoke, target, engine, opts)
    large = tmp / "large.jhp"
    large.write_text("fn main(argc: i64) -> i64 {\nvar x = 42\nif argc == 1 {\n"
                     + "x += 1\n" * 2400 + "x -= 2400\n}\nx\n}")
    layout = tmp / "layout.jhp"
    layout.write_text('include "arch.jhp"\nfn main() -> i64 { size_of(*u8) + arch() }')
    (tmp / "arch.jhp").write_text("fn arch() -> i64 { 1 }")
    (tmp / "arch.aarch64.jhp").write_text("fn arch() -> i64 { 2 }")
    (tmp / "arch.wasm32.jhp").write_text("fn arch() -> i64 { 3 }")
    result = {"x86_64": 9, "aarch64": 10, "wasm32": 7}[target]
    tests = CASES + [(large, [], 42, ""), (large, ["skip"], 42, ""), (layout, [], result, "")]
    tests.extend((path, [], 0, expected) for path, expected in programs.items())
    for path, args, status, output in tests:
        invoke(COMPILER, "build", *opts, path, "--target", target, "-o", program)
        verify(target, program)
        invoke(*engine, program, *args, status=status, output=output)
    print(f"{target} passed {len(tests)} runs including target layout and arithmetic")


def traps(tmp, target):
    # Each result is unused. Optimizing the expression must preserve the
    # trap, including signed remainder overflow on both ARM64 and Wasm.
    src = tmp / "traps.jhp"
    src.write_text("""fn main(argc: i64) -> i64 {
    let min = -9223372036854775808
    if argc == 1 { let a = 42 / (argc - 1) }
    if argc == 2 { let b = 42 % 0 }
    if argc == 3 { let c = min / (2 - argc) }
    if argc == 4 { let d = min % -1 }
    42
}""")
    binary = tmp / f"trap-{target}"
    invoke(COMPILER, "build", "-O3", "--target", target, src, "-o", binary)
    engine = runner(target)
    invoke(*engine, binary, "a", "b", "c", "d", status=42)

    def disable_core():
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))

    for extra in range(4):
        proc = subprocess.run([*engine, binary, *(["x"] * extra)], capture_output=True,
                              timeout=15, preexec_fn=disable_core)
        if target == "wasm32":
            assert proc.returncode == 1 and b"RuntimeError" in proc.stderr, proc
        else:
            trap = signal.SIGTRAP if target == "aarch64" else signal.SIGFPE
            assert proc.returncode in (-trap, 128 + trap), proc
    print(f"{target} retained all four division and remainder traps")


def matrix(tmp, opts):
    images = {}
    starts = {}
    for target in TARGETS:
        dest = tmp / f"jihoop-{target}"
        invoke(COMPILER, "build", *opts, "--target", target, "compiler/main.jhp", "-o", dest)
        images[target] = verify(target, dest)
        if target != "wasm32":
            dest = tmp / f"start-{target}"
            invoke(COMPILER, "build", *opts, "--target", target, "examples/native/start.jhp", "-o", dest)
            starts[target] = verify(target, dest)
    # Cross-compile the SIMD code paths even on machines that cannot
    # execute these instructions. Compare the generated ELF bytes only.
    vector_images = {}
    if opts:
        for source in ("bench/kernels.jhp", "bench/throughput.jhp"):
            args = ("build", *opts, "--target", "x86_64", "-march=x86-64-v4", source)
            dest = tmp / "vector-image"
            invoke(COMPILER, *args, "-o", dest)
            vector_images[args] = verify("x86_64", dest)
    for host in TARGETS:
        if host != "wasm32" and not opts:
            work = tmp / f"bootstrap-{host}"
            work.mkdir()
            invoke("bootstrap/stage1", host, work, *runner(host), env=os.environ)
            second = tmp / f"stage2-{host}"
            invoke(*runner(host), work / "stage1", "build", "compiler/main.jhp", "-o", second)
            assert verify(host, second) == images[host]
        command = [*runner(host, files=True), tmp / f"jihoop-{host}"]
        invoke(*command, "run", "examples/script/pipeline.jhps", output="20\n")
        if host == "wasm32":
            invoke(tool("NODE", "node"), "--no-warnings", "tests/module_identity.mjs", command[-1])
            invoke(*command, "check", "--watch", "tests/modules.jhp", status=1, error="--watch requires Linux")
        else:
            with tempfile.TemporaryDirectory(dir=tmp) as live:
                incremental.notifications(Path(live), command)
        hot = invoke(*command, "check", "--incremental", "--offline", "--cubical-stats", "tests/parameterized.jhp",
                     stdin=b"\n", env={"PATH": "", "JIHOOP_LIB": "lib"}, error="check passed")
        assert hot.stderr.count(b"check passed") == 2 and hot.stderr.count(b", 0 reused") == 1
        assert b"cubical total work=0 nodes=0 " in hot.stderr
        invoke(*command, "check", "--lib", "--offline", "examples/packages/arithmetic/double.jhp")
        invoke(*command, "check", "--lib", "--offline", "lib/std/prelude.jhp")
        invoke(*command, "check", "--lib", "--offline", "lib/libjihoop/crt.jhp")
        for target, expected in starts.items():
            invoke(*command, "check", "--target", target, "--lib", "--offline", "lib/libjihoop/linux.jhp")
            dest = tmp / f"entry-{host}-{target}"
            invoke(*command, "build", *opts, "--target", target, "examples/native/start.jhp", "-o", dest,
                   env={"PATH": "", "JIHOOP_LIB": "lib"})
            assert verify(target, dest) == expected, (host, target)
        # Exercise specialization and compile-time record access on each
        # host as well as running the cross-compiled results on each target.
        for source in ("modules", "parameterized", "multi", "record_eval", "pipe_types", "constructor_hints"):
            dest = tmp / source
            invoke(*command, "build", *opts, f"tests/{source}.jhp", "-o", dest,
                   env={"PATH": "", "JIHOOP_LIB": "lib"})
            invoke(*runner(host), dest, status=42)
        # Work and cache counters depend on term construction order. They
        # must be independent of host addresses, word size and optimization.
        for args, status, message in [
            (("--cubical-stats", "--cubical-budget", "50000", "--cubical-total", "100000"), 0, "replayed="),
            (("--cubical-budget", "2"), 1, "cubical normalization budget exceeded"),
        ]:
            flags = ("check", *args, "tests/kernel.jhp")
            expected = invoke(COMPILER, *flags, status=status, error=message)
            actual = invoke(*command, *flags, status=status, error=message)
            assert expected.stderr == actual.stderr, host
        docs.check_reader(command, invoke)
        with tempfile.TemporaryDirectory(dir=tmp) as folder:
            packages.cross(Path(os.path.relpath(folder)), command, invoke, host, runner(host), COMPILER)
        if host != "wasm32":
            with tempfile.TemporaryDirectory(dir=tmp) as folder:
                docs.local_manual(Path(folder), command[-1], invoke, runner(host))
        for library, program in (
            ("foundations/univalence", "cubical"), ("foundations/cubical", "kernel"),
            ("foundations/sets", "levels"), ("algebra/f2", "tactics"), ("hit", "hit"),
            ("families", "families"), ("algebra", "algebra"), ("cardinal", "cardinal"),
            ("geometry", "scheme"),
            ("topology/torusgroup", "torusgroup"), ("topology", "topology"),
            ("topology/abelianization", "eightgroup"), ("foundations/settrunc", "settrunc"),
            ("algebra/quotgroup", "quotient"), ("topology/winding", "pathfields"),
            ("algebra/image", "firstiso"), ("algebra/modtwo", "modtwo"), ("category/yoneda", "yoneda"),
            ("category/kleisli", "monad"), ("data/rose", "rose"), ("inductive", "inductive"),
        ):
            invoke(*command, "check", f"lib/libmath/{library}.jhp")
            sample = tmp / program
            invoke(*command, "build", *opts, f"tests/{program}.jhp", "-o", sample)
            invoke(*runner(host), sample, status=42)
        # Exercise the algebra, classical truncation, structure sheaf
        # and all-degree self-intersection proof with each host.
        for library in ("derived/core", "derived/affine", "derived/spec", "derived"):
            invoke(*command, "check", "--offline", f"lib/libmath/{library}.jhp")
        invoke(*command, "check", "--offline", "tests/math.jhp")
        # Check the filtered complex, the two installed frames and the
        # Laurent coordinate formulas with each host's cubical kernel.
        for proof in ("hodgepage", "linebundle", "linecharts"):
            invoke(*command, "check", "--offline", f"tests/{proof}.jhp",
                   env={"PATH": "", "JIHOOP_LIB": "lib"}, timeout=30)
        # First build the host compiler with no explicit target.
        dest = tmp / f"rebuilt-{host}"
        for target in (host, *(t for t in TARGETS if t != host)):
            flags = [] if target == host else ["--target", target]
            invoke(*command, "build", *opts, "compiler/main.jhp", *flags, "-o", dest)
            assert verify(target, dest) == images[target], (host, target)
        for args, expected in vector_images.items():
            invoke(*command, *args, "-o", dest)
            assert verify("x86_64", dest) == expected, (host, args)
        for path, msg in FAILURES.items():
            args = ["check", *opts, "--target", "x86_64", path]
            expected = invoke(COMPILER, *args, status=1, error=msg)
            result = invoke(*command, *args, status=1, error=msg)
            assert result.stderr == expected.stderr, (host, path)
        alias = tmp / f"alias-{host}.jhp"
        alias.write_text("fn main() {}")
        invoke(*command, "build", alias, "-o", alias, status=1, error="replace an input")
        assert alias.read_text() == "fn main() {}"
        print(f"{host} reproduced all three compiler images and matched diagnostics")


def rejection(tmp):
    invoke(COMPILER, "check", "--target", "invalid", "a.jhp", status=1, error="unknown target")
    invoke(COMPILER, "run", "--target", "wasm32", "a.jhp", status=1, error="native Linux target")
    for expression, message in [
        ("syscall(1)", "syscall is unavailable on wasm32"),
        ("wasi_fd_write(1)", "wrong number of arguments"),
        ("comptime wasm_memory_grow(1)", "host calls are unavailable in comptime"),
    ]:
        source = tmp / "invalid.jhp"
        source.write_text("fn main() { " + expression + " }")
        invoke(COMPILER, "check", "--target", "wasm32", source, status=1, error=message)


if __name__ == "__main__":
    for target in TARGETS:
        runner(target)
    with tempfile.TemporaryDirectory(dir="out") as folder:
        work = Path(os.path.relpath(folder))
        rejection(work)
        for target in TARGETS:
            traps(work, target)
        for options in [(), ("-O3",)]:
            print(f"Checking {options or 'default'} code generation")
            programs = optimizer.generated(work, bool(options))
            for target in TARGETS:
                execute(work, target, options, programs)
            matrix(work, options)
