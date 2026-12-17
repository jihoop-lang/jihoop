"""Check a release directory against a fresh build from the same tag."""

import gzip
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile


ASSETS = {
    "jihoop-aarch64-linux.gz": "aarch64",
    "jihoop-x86_64-linux.gz": "x86_64",
    "jihoop.wasm": "wasm32",
}


def check(folder):
    expected = set(ASSETS) | {"SHA256SUMS"}
    actual = {path.name for path in folder.iterdir()}
    assert actual == expected, f"unexpected or missing release files: {actual ^ expected}"
    sums = []
    with tempfile.TemporaryDirectory(dir="out") as work:
        rebuilt = Path(work) / "compiler"
        for name, target in ASSETS.items():
            data = (folder / name).read_bytes()
            sums.append(f"{hashlib.sha256(data).hexdigest()}  {name}\n")
            image = data if target == "wasm32" else gzip.decompress(data)
            subprocess.run(["out/jihoop", "build", "-O3", "--target", target,
                            "compiler/main.jhp", "-o", rebuilt], check=True)
            assert image == rebuilt.read_bytes(), f"{name} differs from the compiler output"
            for source in Path("lib").rglob("*.jhp"):
                assert source.read_bytes() not in image, f"{name} embeds {source}"
    assert (folder / "SHA256SUMS").read_text() == "".join(sums), "incorrect SHA256SUMS"
    print("Release contains only three reproducible compilers and SHA256SUMS")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
