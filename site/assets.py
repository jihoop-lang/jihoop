"""Stage the installer, offline examples and library for the browser worker."""

import json
from pathlib import Path
import sys


def files(root, names):
    return {name: (root / name).read_text() for name in names}


def write(dest, name, data):
    (dest / name).write_text(json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


def installer(dest):
    version = Path("bootstrap/VERSION").read_text().strip()
    sums = (dest / "downloads/SHA256SUMS").read_text().splitlines()
    digests = {name: digest for digest, name in map(str.split, sums)}
    template = Path("site/install.sh").read_text().replace("@VERSION@", version)
    for arch in ("x86_64", "aarch64"):
        digest = digests[f"jihoop-v{version}-{arch}-linux.tar.gz"]
        template = template.replace(f"@{arch.upper()}_SHA256@", digest)
    (dest / "install.sh").write_text(template)


def projects():
    local = files(Path("examples/packages"), ["jihoop.jihoop", "arithmetic/double.jhp"])
    root = Path("site/projects/release")
    release = files(root, ["jihoop.jihoop", "jihoop.lock"])
    rev = release["jihoop.lock"].split(' commit "')[-1].split('"')[0]
    prefix = f".jihoop/deps/{rev}/"
    release.update(files(root, [prefix + ".git/HEAD", prefix + "lib/option.jp"]))
    return {"local": local, "release": release}


def main(dest):
    installer(dest)
    library = {str(p): p.read_text() for p in Path("lib").rglob("*.jhp") if not p.is_symlink()}
    examples = {str(p): p.read_text() for p in Path("examples").glob("*.jhp") if not p.is_symlink()}
    examples["examples/hello.jhp"] = Path("site/hello.jhp").read_text()
    examples.update(files(Path("."), ["examples/modules/switch.jhp"]))
    write(dest, "lib.json", library)
    write(dest, "examples.json", examples)
    write(dest, "projects.json", projects())


if __name__ == "__main__":
    main(Path(sys.argv[1]))
