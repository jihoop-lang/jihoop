"""Measure Linux process creation and calls through each revision's library."""

import argparse
import json
import os
from pathlib import Path
import statistics
import subprocess
import tempfile
import time

from run import NATIVE, cpu_model, pin_cpu, sha256, version


CASES = {
    "startup": (64, "fn main() -> i64 { 0 }"),
    "getpid": (500_000, "if os_id() <= 0 { return 1 }"),
    "write": (500_000, 'if os_write(1, "x", 1) != 1 { return 1 }'),
    "map_unmap": (16_384, """let m = os_map(4096)
        if m < 0 { return 1 }
        os_unmap(m as *u8, 4096)"""),
}


def code_bytes(compiler, source, target, dest):
    # Share the ELF reader with bench/code_size.jhps outside the timed runs.
    script = 'import "bench/image.jhps" { code_bytes }\nprintln(code_bytes(args[0], args[1], args[2], args[3]))'
    return int(subprocess.check_output(["out/jihoop", "-c", script, compiler, source, target, dest]))


def program(case, root):
    count, body = CASES[case]
    if case == "startup":
        return body + "\n"
    # Use the interface provided by each checkout. Pre-0.8 io.jhp
    # included the platform functions directly.
    header = ('import "@libjihoop/platform.jhp" *' if (root / "lib/libjihoop/platform.jhp").is_file()
              else 'include "@std/io.jhp"')
    return f'''{header}
fn main() -> i64 {{
    var i = 0
    while i < {count} {{
        {body}
        i += 1
    }}
    0
}}
'''


def run_batch(exe, batch, actions):
    argv = [exe]
    start = time.perf_counter_ns()
    for _ in range(batch):
        child = os.posix_spawn(exe, argv, {}, file_actions=actions)
        pid, status = os.waitpid(child, 0)
        if pid != child or status:
            raise RuntimeError(f"{exe} returned wait status {status}")
    return time.perf_counter_ns() - start


def measure(folder, roots, flags, case, repeats, actions):
    source = folder / "runtime.jhp"
    sources = {name: program(case, root) for name, root in roots.items()}
    binaries = {}
    for name, root in roots.items():
        source.write_text(sources[name])
        binary = folder / name
        env = dict(os.environ, JIHOOP_LIB=str((root / "lib").resolve()))
        subprocess.run([root / "out/jihoop", "build", *flags, source, "-o", binary], check=True, env=env)
        binaries[name] = binary
    count, _ = CASES[case]
    batch = count if case == "startup" else 1
    samples = {name: [] for name in binaries}
    for trial in range(-2, repeats):
        order = reversed(binaries) if trial % 2 else binaries
        for name in order:
            elapsed = run_batch(str(binaries[name]), batch, actions)
            if trial >= 0:
                samples[name].append(elapsed)
    return {
        "source": sources["current"], "previous_source": sources["previous"],
        "flags": flags, "n": count, "batch": batch,
        "binary_sha256": {name: sha256(path) for name, path in binaries.items()},
        "samples_ns": samples,
        "median_ns_per_op": {name: statistics.median(ns) / count for name, ns in samples.items()},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("previous", type=Path, help="bootstrapped tree with its own library")
    parser.add_argument("--cpu", type=int)
    parser.add_argument("--repeats", type=int, default=24)
    parser.add_argument("--json", type=Path)
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error("use positive repeats")
    cpu = pin_cpu(parser, args.cpu)
    roots = {"previous": args.previous, "current": Path(".")}
    report = {"model": cpu_model(), "cpu": cpu, "repeats": args.repeats,
              "compilers": {}, "results": {}}
    with tempfile.TemporaryDirectory(dir="out") as temporary, open(os.devnull, "wb") as sink:
        folder = Path(temporary)
        actions = [(os.POSIX_SPAWN_DUP2, sink.fileno(), 1)]
        empty = folder / "empty.jhp"
        empty.write_text(program("startup", Path(".")))
        for name, root in roots.items():
            compiler = root / "out/jihoop"
            sizes = {target: code_bytes(compiler, empty, target, folder / "elf")
                     for target in ("x86_64", "aarch64")}
            report["compilers"][name] = {"version": version(compiler), "sha256": sha256(compiler),
                                         "empty_main_O3_text_bytes": sizes}
        print(f"{report['model']}, CPU {cpu}, {args.repeats} trials, median ns per operation")
        print("mode     operation       previous      current   change")
        for mode, flags in [("native", NATIVE), ("O0", ["-O0"])]:
            for case in CASES:
                result = measure(folder, roots, flags, case, args.repeats, actions)
                report["results"][f"{mode}-{case}"] = result
                previous, current = result["median_ns_per_op"].values()
                print(f"{mode:9}{case:12}{previous:12.2f}{current:13.2f}{current / previous - 1:+9.2%}")
    if args.json:
        args.json.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
