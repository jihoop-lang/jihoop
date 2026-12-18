"""Compare optimized ELF text segments and complete Wasm modules on identical input."""

import argparse
import os
from pathlib import Path
import struct
import subprocess
import tempfile


SOURCES = ("examples/result.jhp", "bench/kernels.jhp", "bench/throughput.jhp", "compiler/main.jhp")


def measure(compiler, source, target, dest):
    env = dict(os.environ, JIHOOP_LIB=str(Path("lib").resolve()))
    subprocess.run([compiler, "build", "-O3", "--target", target, source, "-o", dest],
                   env=env, check=True)
    data = dest.read_bytes()
    if target == "wasm32":
        assert data.startswith(b"\0asm\1\0\0\0")
        return len(data)
    # Exclude ELF headers, literal data and the padding to a 64 KiB page.
    machine = {"aarch64": 183, "x86_64": 62}[target]
    assert data[:4] == b"\x7fELF" and struct.unpack_from("<H", data, 18)[0] == machine
    offset = struct.unpack_from("<Q", data, 32)[0]
    step, count = struct.unpack_from("<HH", data, 54)
    segments = [struct.unpack_from("<IIQQQQQQ", data, offset + i * step) for i in range(count)]
    (text,) = [s[5] for s in segments if s[0] == 1 and s[1] & 1]
    return text


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("previous", type=Path, help="path to an older jihoop executable")
    parser.add_argument("--current", type=Path, default=Path("out/jihoop"))
    args = parser.parse_args()
    compilers = [args.previous.resolve(), args.current.resolve()]
    for name, exe in zip(("previous", "current"), compilers):
        print(name, subprocess.check_output([exe, "--version"], text=True).strip())
    print(f"{'input':24} {'target':9} {'previous':>10} {'current':>10} {'change':>8}")
    with tempfile.TemporaryDirectory() as folder:
        dest = Path(folder) / "image"
        for source in SOURCES:
            for target in ("aarch64", "wasm32"):
                before, after = [measure(c, source, target, dest) for c in compilers]
                print(f"{source:24} {target:9} {before:10,} {after:10,} {after / before - 1:+8.1%}")


if __name__ == "__main__":
    main()
