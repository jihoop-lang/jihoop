"""Compare two optimized jihoop compilers building one fixed source tree."""

import argparse
import json
from pathlib import Path
import statistics
import subprocess
import tempfile
import time

from run import NATIVE, cpu_model, pin_cpu, sha256


def compiler_source(root):
    # Historical benchmark revisions used the original extension.
    source = root / "compiler/main.jhp"
    return source if source.is_file() else source.with_suffix(".jp")


def compilers(previous, folder):
    images = {}
    for name, root in [("previous", previous), ("current", Path("."))]:
        compiler = root / "out/jihoop"
        build = ["build", *NATIVE, compiler_source(root), "-o"]
        binary = folder / name
        subprocess.run([compiler, *build, binary], check=True)
        # Verify that this optimized compiler reproduces itself before timing.
        copy = folder / "rebuilt"
        subprocess.run([binary, *build, copy], check=True)
        if copy.read_bytes() != binary.read_bytes():
            raise RuntimeError(f"{name} compiler failed its self-build")
        images[name] = {"bootstrap_sha256": sha256(compiler), "sha256": sha256(binary),
                        "bytes": binary.stat().st_size}
    return images


def measure(folder, source, flags, repeats):
    names = ("previous", "current")
    samples = {name: [] for name in names}
    images = {}
    dest = folder / "program"
    args = [*flags, source]
    if flags[0] == "build":
        args.extend(["-o", dest])
    for trial in range(-1, repeats):
        for name in names[::1 if trial % 2 == 0 else -1]:
            start = time.perf_counter_ns()
            subprocess.run([folder / name, *args], check=True, timeout=120)
            elapsed = time.perf_counter_ns() - start
            if trial >= 0:
                samples[name].append(elapsed)
            if flags[0] == "build":
                image = {"sha256": sha256(dest), "bytes": dest.stat().st_size}
                if images.setdefault(name, image) != image:
                    raise RuntimeError(f"{name} compiler generated inconsistent output")
    times = {name: statistics.median(ns) / 1e6 for name, ns in samples.items()}
    return {"samples_ns": samples, "median_ms": times, "outputs": images}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("previous", type=Path, help="earlier tree with its own bootstrapped out/jihoop")
    parser.add_argument("--cpu", type=int)
    parser.add_argument("--repeats", type=int, default=20)
    parser.add_argument("--json", type=Path)
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error("use positive repeats")
    cpu = pin_cpu(parser, args.cpu)
    source = compiler_source(args.previous)
    with tempfile.TemporaryDirectory(dir="out") as temporary:
        folder = Path(temporary)
        report = {"model": cpu_model(), "cpu": cpu, "source": str(source),
                  "repeats": args.repeats, "compiler_flags": NATIVE,
                  "compilers": compilers(args.previous, folder), "results": {}}
        print(f"{report['model']}, CPU {cpu}, {args.repeats} trials, median milliseconds")
        print("operation    previous   current  previous/current")
        for flags in [["check"], ["build"], ["build", "-O3"]]:
            result = measure(folder, source, flags, args.repeats)
            name = " ".join(flags)
            report["results"][name] = result
            times = result["median_ms"]
            prev, now = times["previous"], times["current"]
            print(f"{name:<12}{prev:9.3f}{now:10.3f}{prev / now:12.3f}x")
        if args.json:
            args.json.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
