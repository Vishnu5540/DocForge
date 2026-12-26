"""Collect wheel notices and flag files that need separate attribution review."""

import hashlib
import json
import re
from importlib.metadata import distribution
from pathlib import Path

from packaging.requirements import Requirement
from packaging.utils import canonicalize_name


def locked(path):
    for line in Path(path).read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        req = Requirement(line)
        if not req.marker or req.marker.evaluate():
            yield canonicalize_name(req.name), req


def collect():
    root = Path("wheel-review")
    root.mkdir(exist_ok=True)
    runtime = dict(locked("requirements.txt"))
    inventory = []
    issues = []
    for name, req in locked("requirements-dev.txt"):
        dist = distribution(name)
        assert dist.version in req.specifier
        meta = dist.metadata
        license_text = (
            meta.get("License-Expression")
            or meta.get("License")
            or ", ".join(
                c for c in meta.get_all("Classifier", []) if c.startswith("License")
            )
        )
        for dep in dist.requires or []:
            if canonicalize_name(Requirement(dep).name) == "pillow":
                print("PILLOW EDGE", name, dep)
        row = {
            "name": name,
            "version": dist.version,
            "runtime": name in runtime,
            "license": license_text,
            "source": f"https://pypi.org/project/{name}/{dist.version}/",
            "files": [],
        }
        inventory.append(row)
        notices = native = web = 0
        for item in dist.files or []:
            path = Path(str(item))
            if path.is_absolute() or ".." in path.parts:
                continue
            suffix = path.suffix.lower()
            kind = ""
            if re.search(
                r"(^|[/._-])(licen[cs]es?|copying|copyright|notices?|authors|ofl|third.party.notices)([./_-]|$)",
                path.as_posix(),
                re.IGNORECASE,
            ) and suffix not in (".py", ".pyc", ".pyd", ".so"):
                kind = "notice"
                notices += 1
            elif suffix in (".dll", ".pyd", ".so", ".dylib") or ".so." in path.name:
                kind = "native"
                native += 1
            elif suffix in (
                ".js",
                ".mjs",
                ".css",
                ".woff",
                ".woff2",
                ".ttf",
                ".otf",
                ".wasm",
            ):
                kind = "frontend"
                web += 1
            if not kind:
                continue
            data = Path(dist.locate_file(item)).read_bytes()
            if (
                kind == "native"
                and name in runtime
                and suffix != ".pyd"
                and ".cpython-" not in path.name
            ):
                print("BINARY", name, path.name)
            if kind == "frontend" and suffix not in (".js", ".css", ".mjs"):
                print("ASSET", name, path.name)
            if kind == "notice":
                dest = root / name / path
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(data)
                if name in runtime:
                    print("TEXT", name, path.as_posix())
                    for line in data.decode(errors="replace").splitlines():
                        if re.search(
                            r"GNU |GPL|copyleft|OpenBLAS|runtime exception|Mozilla Public",
                            line,
                            re.IGNORECASE,
                        ):
                            print("CHECK", name, line.strip()[:130])
            if kind == "frontend" and suffix in (".js", ".mjs", ".css"):
                comments = re.findall(
                    rb"/\*(?:!|[^*]{0,100}@license).*?\*/", data, re.DOTALL
                )
                if comments:
                    print("CREDITS", name, path.name, len(comments))
                    dest = root / name / (path.as_posix() + ".credits.txt")
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_bytes(b"\n".join(comments))
            row["files"].append(
                [kind, path.as_posix(), hashlib.sha256(data).hexdigest()]
            )
        if name in {"streamlit", "packageurl-python"}:
            text = (Path("notices") / name / "LICENSE").read_bytes()
            dest = root / name / "LICENSE"
            dest.parent.mkdir(exist_ok=True, parents=True)
            dest.write_bytes(text)
            notices += 1
        print("PACKAGE", name, dist.version, notices, native, web)
        if not license_text or re.search(r"\bA?GPL\b", license_text, re.IGNORECASE):
            issues.append(name)
    (root / "inventory.json").write_text(json.dumps(inventory, indent=2))
    assert set(runtime) <= {p["name"] for p in inventory}
    assert not issues, issues


if __name__ == "__main__":
    collect()
