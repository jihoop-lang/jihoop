"""Compile once, check every result, time whole processes on one logical CPU."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import statistics
import subprocess
import tempfile
import time


# Arguments are supplied at runtime to both executables, including lengths.
WORK = {
    "lcg": (1, 70_000_000),
    "mix": (2, 40_000_000),
    "gcd": (3, 1_000_000),
    "fib": (4, 38),
    "dot": (5, 60_000),
    "bytes": (6, 65_536),
    "stream": (7, 70_000_000),
}
THROUGHPUT = {
    "dotwin": (1, 60_000),
    # Same ID as dotwin. Visit every window exactly once, so no
    # complete cycle can be reused.
    "dotonce": (1, 8_192),
    "bytewin": (2, 32_768),
    "above": (3, 32_768),
    "axpy": (4, 50_000),
    "axpyshift": (9, 50_000),
    "fnv": (5, 40_000_000),
    "fnvshift": (8, 40_000_000),
    "divmod": (6, 15_000_000),
    "search": (7, 1_000_000),
}
SUITES = {"kernels": WORK, "throughput": THROUGHPUT}
NATIVE = ["-O3", "-march=native"]


def compiler_path(value):
    path = Path(value)
    if path.is_file():
        return path if path.parent != Path(".") else path.resolve()
    exe = shutil.which(value)
    if not exe:
        raise argparse.ArgumentTypeError(f"cannot find compiler {value}")
    return Path(exe)


def workload_source(path):
    # Allow exactly the library header migration. The actual workloads
    # must still agree byte for byte with the comparison tree.
    return path.read_bytes().replace(
        b'include "../lib/io.jhp"\ninclude "../lib/arena.jhp"\n',
        b'import "../lib/std/arena.jhp" { alloc, arena, release }\n'
        b'import "../lib/std/io.jhp" { print_int, println }\n', 1)


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cc", default=os.getenv("CC", "gcc"))
    parser.add_argument("--compiler", type=compiler_path, default="out/jihoop")
    baseline = parser.add_mutually_exclusive_group()
    baseline.add_argument("--baseline", type=compiler_path, help="compare an earlier compiler on the current tree")
    baseline.add_argument("--baseline-root", type=Path, help="use a bootstrapped tree with its own library")
    parser.add_argument("--pair", choices=["native", "O3"], help="time only the two jihoop revisions, alternating order")
    parser.add_argument("--suite", choices=SUITES, default="kernels")
    parser.add_argument("--cpu", type=int, help="logical CPU in the allowed affinity mask")
    parser.add_argument("--repeats", type=int, default=7)
    parser.add_argument("--seed", type=int, default=424242)
    parser.add_argument("--quick", action="store_true", help="smaller inputs for smoke tests")
    parser.add_argument("--only", choices=[*WORK, *THROUGHPUT], nargs="+")
    parser.add_argument("--json", type=Path, help="save individual samples and machine details")
    args = parser.parse_args()
    if args.only and not set(args.only) <= SUITES[args.suite].keys():
        parser.error(f"choose workloads from the {args.suite} suite")
    if args.repeats < 1 or not 1 <= args.seed < 2**31:
        parser.error("use positive repeats and a seed between 1 and 2147483647")
    args.source = Path(f"bench/{args.suite}.jhp")
    args.previous_source = args.source
    if args.baseline_root:
        args.baseline = args.baseline_root / "out/jihoop"
        args.previous_source = args.baseline_root / args.source
        if not args.baseline.is_file() or not args.previous_source.is_file():
            parser.error("the baseline tree must contain out/jihoop and the selected benchmark")
        if workload_source(args.previous_source) != workload_source(args.source):
            parser.error("the baseline and current benchmark sources differ")
    if args.pair and not args.baseline:
        parser.error("--pair requires --baseline or --baseline-root")
    args.cpu = pin_cpu(parser, args.cpu)
    return args


def pin_cpu(parser, cpu):
    if platform.system() != "Linux" or platform.machine() != "x86_64":
        parser.error("this benchmark includes -march=native and requires Linux x86-64")
    cpus = sorted(os.sched_getaffinity(0))
    if cpu is None:
        cpu = cpus[len(cpus) // 3]
    if cpu not in cpus:
        parser.error(f"choose an allowed CPU from {cpus}")
    os.sched_setaffinity(0, {cpu})
    return cpu


def cpu_model():
    return next((s.split(":", 1)[1].strip() for s in Path("/proc/cpuinfo").read_text().splitlines()
                 if s.startswith("model name")), platform.machine())


def compile_variants(args, folder):
    source = str(args.source)
    variants = {"C": [args.cc, *NATIVE, f"bench/{args.suite}.c"]}
    if args.baseline:
        flags = ["-O3"] if args.pair == "O3" else NATIVE
        variants["previous"] = [str(args.baseline), "build", *flags, str(args.previous_source)]
    else:
        variants["default"] = [str(args.compiler), "build", source]
    if args.pair != "native":
        variants["O3"] = [str(args.compiler), "build", "-O3", source]
    if args.pair != "O3":
        variants["native"] = [str(args.compiler), "build", *NATIVE, source]
    for name, command in variants.items():
        subprocess.run([*command, "-o", folder / name], check=True)
    return variants


def run_one(binary, workload, iterations, seed):
    cmd = [binary, str(workload), str(iterations), str(seed)]
    start = time.perf_counter_ns()
    result = subprocess.run(cmd, stdout=subprocess.PIPE, check=True, timeout=120)
    end = time.perf_counter_ns()
    if not result.stdout.strip().removeprefix(b"-").isdigit():
        raise RuntimeError(f"{cmd} produced {result.stdout!r}")
    return result.stdout, end - start


def measure(folder, variants, names, index, n, args):
    samples = {name: [] for name in names}
    # Verify distinct, untimed inputs before warming up on the measured one.
    for count, seed in [(0, 37), (3, args.seed + 1), (17, 12345), (n, args.seed)]:
        expected = None
        for name in variants:
            output, _ = run_one(folder / name, index, count, seed)
            if expected is None:
                expected = output
            if output != expected:
                raise ValueError(f"{name} case {index} with {count}, {seed} gave {output!r}, expected {expected!r}")
    # For paired timings the final correctness check warmed up A, B. Warm up B, A too.
    for trial in range(-1 if args.pair else 0, args.repeats):
        offset = trial % len(names)
        for name in names[offset:] + names[:offset]:
            output, ns = run_one(folder / name, index, n, args.seed)
            if output != expected:
                raise ValueError(f"incorrect timed result from {name} for case {index}")
            if trial >= 0:
                samples[name].append(ns)
    times = {name: statistics.median(ns) / 1e6 for name, ns in samples.items()}
    return {"id": index, "n": n, "checksum": int(expected), "samples_ns": samples, "median_ms": times}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def version(exe):
    return subprocess.check_output([exe, "--version"], text=True).splitlines()[0]


def main():
    args = arguments()
    model = cpu_model()
    with tempfile.TemporaryDirectory(dir="out") as temporary:
        folder = Path(temporary)
        variants = compile_variants(args, folder)
        report = {
            "model": model, "cpu": args.cpu, "arch": platform.machine(),
            "suite": args.suite,
            "cc": version(args.cc), "compiler": version(args.compiler),
            "variants": variants, "seed": args.seed, "repeats": args.repeats,
            "compiler_sha256": sha256(args.compiler),
            "source_sha256": {str(p): sha256(p) for p in
                              (Path(f"bench/{args.suite}.c"), Path(f"bench/{args.suite}.jhp"))},
            "binary_sha256": {name: sha256(folder / name) for name in variants},
            "quick": args.quick, "results": {},
        }
        if args.baseline:
            report["baseline"] = version(args.baseline)
            report["baseline_sha256"] = sha256(args.baseline)
            report["source_sha256"][str(args.previous_source)] = sha256(args.previous_source)
        if args.pair:
            report["pair"] = args.pair
        names = ["previous", args.pair] if args.pair else list(variants)
        numerator, denominator = ("previous", args.pair) if args.pair else ("C", "native")
        print(f"{model}, CPU {args.cpu}, {report['cc']}, {report['compiler']}", flush=True)
        print(f"{args.repeats} rotated trials, median milliseconds, C and native use -O3 -march=native")
        headings = "".join(f"{name:>10}" for name in names)
        print(f"workload        n{headings}  {numerator}/{denominator}", flush=True)
        for name, (index, n) in SUITES[args.suite].items():
            if args.only and name not in args.only:
                continue
            if args.quick:
                n = 24 if name == "fib" else max(1, n // 64)
            result = measure(folder, variants, names, index, n, args)
            report["results"][name] = result
            times = result["median_ms"]
            row = "".join(f"{ms:10.3f}" for ms in times.values())
            print(f"{name:<8} {n:8d}{row} {times[numerator] / times[denominator]:8.3f}x", flush=True)
        if args.json:
            args.json.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
