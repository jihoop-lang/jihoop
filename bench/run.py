"""Compile once, check every result, time whole processes on one logical CPU."""

import argparse
import json
import os
from pathlib import Path
import platform
import statistics
import subprocess
import tempfile
import time


# Arguments are supplied at runtime to both executables, including lengths.
WORK = {
    "lcg": 70_000_000,
    "mix": 40_000_000,
    "gcd": 1_000_000,
    "fib": 38,
    "dot": 60_000,
    "bytes": 65_536,
    "stream": 70_000_000,
}
NATIVE = ["-O3", "-march=native"]


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    if platform.machine() != "x86_64":
        parser.error("this benchmark includes -march=native and requires Linux x86-64")
    parser.add_argument("--cc", default=os.getenv("CC", "gcc"))
    parser.add_argument("--compiler", type=Path, default=Path("out/jihoop"))
    parser.add_argument("--cpu", type=int, help="logical CPU in the allowed affinity mask")
    parser.add_argument("--repeats", type=int, default=7)
    parser.add_argument("--seed", type=int, default=424242)
    parser.add_argument("--quick", action="store_true", help="smaller inputs for smoke tests")
    parser.add_argument("--only", choices=list(WORK), nargs="+")
    parser.add_argument("--json", type=Path, help="save individual samples and machine details")
    args = parser.parse_args()
    if args.repeats < 1 or not 1 <= args.seed < 2**31:
        parser.error("use positive repeats and a seed between 1 and 2147483647")
    cpus = sorted(os.sched_getaffinity(0))
    if args.cpu is None:
        args.cpu = cpus[len(cpus) // 3]
    if args.cpu not in cpus:
        parser.error(f"choose an allowed CPU from {cpus}")
    return args


def compile_variants(args, folder):
    variants = {
        "C": [args.cc, *NATIVE, "bench/kernels.c"],
        "default": [str(args.compiler), "build", "bench/kernels.jp"],
        "O3": [str(args.compiler), "build", "-O3", "bench/kernels.jp"],
        "native": [str(args.compiler), "build", *NATIVE, "bench/kernels.jp"],
    }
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


def measure(folder, variants, index, n, args):
    samples = {variant: [] for variant in variants}
    names = list(variants)
    # Verify distinct, untimed inputs before warming up on the measured one.
    for count, seed in [(0, 37), (3, args.seed + 1), (17, 12345), (n, args.seed)]:
        expected = None
        for name in names:
            output, _ = run_one(folder / name, index, count, seed)
            if expected is None:
                expected = output
            if output != expected:
                raise ValueError(f"{name} case {index} with {count}, {seed} gave {output!r}, expected {expected!r}")
    for trial in range(args.repeats):
        offset = trial % len(names)
        for name in names[offset:] + names[:offset]:
            output, ns = run_one(folder / name, index, n, args.seed)
            if output != expected:
                raise ValueError(f"incorrect timed result from {name} for case {index}")
            samples[name].append(ns)
    times = {name: statistics.median(ns) / 1e6 for name, ns in samples.items()}
    return {"n": n, "checksum": int(expected), "samples_ns": samples, "median_ms": times}


def version(exe):
    return subprocess.check_output([exe, "--version"], text=True).splitlines()[0]


def main():
    args = arguments()
    model = next((s.split(":", 1)[1].strip() for s in Path("/proc/cpuinfo").read_text().splitlines()
                  if s.startswith("model name")), platform.machine())
    os.sched_setaffinity(0, {args.cpu})
    with tempfile.TemporaryDirectory(dir="out") as temporary:
        folder = Path(temporary)
        variants = compile_variants(args, folder)
        report = {
            "model": model, "cpu": args.cpu, "arch": platform.machine(),
            "cc": version(args.cc), "compiler": version(args.compiler),
            "variants": variants, "seed": args.seed, "repeats": args.repeats,
            "quick": args.quick, "results": {},
        }
        print(f"{model}, CPU {args.cpu}, {report['cc']}, {report['compiler']}", flush=True)
        print(f"{args.repeats} rotated trials, median milliseconds, C and native use -O3 -march=native")
        print("workload        n         C   default        O3    native  C/native", flush=True)
        for index, (name, n) in enumerate(WORK.items(), start=1):
            if args.only and name not in args.only:
                continue
            if args.quick:
                n = 24 if name == "fib" else max(1, n // 64)
            result = measure(folder, variants, index, n, args)
            report["results"][name] = result
            times = result["median_ms"]
            row = "".join(f"{ms:10.3f}" for ms in times.values())
            print(f"{name:<8} {n:8d}{row} {times['C'] / times['native']:8.3f}x", flush=True)
        if args.json:
            args.json.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
