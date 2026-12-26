"""Verify the Linux server-only exception against an official NumPy wheel."""

import hashlib
import json
import sys
from importlib.metadata import distribution
from pathlib import Path
from zipfile import ZipFile

import requests

VERSION = "2.5.5"
LICENSE = "GPL-3.0-or-later WITH GCC-exception-3.1"
ROOT = Path("wheel-review")
WHEEL_SHA = "704d819265e5d1064d932968e9ee85fff2103ccc78c05b878c06943ba27b8507"
TERMS_SHA = "8c3433f4b8b93e30a2b54a376ef8d0576a3e1e8d14b14eb288da0a75e0c99627"


def approved(record):
    return (
        record.get("scope") == "linux-server-execution-only"
        and record.get("version") == VERSION
        and record.get("license") == LICENSE
        and record.get("sha256") == WHEEL_SHA
        and record.get("license_sha256") == TERMS_SHA
        and record.get("verified_files") == 923
        and len(record.get("native", {})) == 20
    )


def digest(data):
    return hashlib.sha256(data).hexdigest()


def verify_wheel(path, expected, installed):
    if digest(path.read_bytes()) != expected:
        raise ValueError("NumPy archive digest mismatch")
    files = {}
    with ZipFile(path) as wheel:
        for member in wheel.infolist():
            name = member.filename
            if member.is_dir() or name.endswith(".dist-info/RECORD"):
                continue
            if not name.startswith(("numpy/", "numpy.libs/", "numpy-")):
                raise ValueError("Unreviewed NumPy wheel layout")
            content = wheel.read(member)
            if installed.locate_file(name).read_bytes() != content:
                raise ValueError("Installed NumPy differs from upstream")
            files[name] = digest(content)
    native = {
        str(p)
        for p in installed.files or []
        if str(p).endswith(".so") or ".so." in str(p)
    }
    if not native or not native <= files.keys():
        raise ValueError("Unexpected NumPy native inventory")
    return files, native


def verify():
    installed = distribution("numpy")
    if sys.platform != "linux" or installed.version != VERSION:
        raise ValueError("Exception restricted to the reviewed Linux NumPy version")
    (path,) = Path("wheel-input").glob("numpy-*.whl")
    response = requests.get(f"https://pypi.org/pypi/numpy/{VERSION}/json", timeout=30)
    response.raise_for_status()
    (release,) = (
        r
        for r in response.json()["urls"]
        if r["filename"] == path.name
        and not r["yanked"]
        and r["packagetype"] == "bdist_wheel"
    )
    expected = release["digests"]["sha256"]
    files, native = verify_wheel(path, expected, installed)
    (license_path,) = [
        k for k in files if k.endswith(".dist-info/licenses/LICENSE.txt")
    ]
    terms = installed.locate_file(license_path).read_text(encoding="utf-8")
    if LICENSE not in terms or "GCC RUNTIME LIBRARY EXCEPTION" not in terms.upper():
        raise ValueError("Expected exception text not found")
    if "unlimited permission to run the unmodified Program" not in " ".join(
        terms.split()
    ):
        raise ValueError("Missing GPL execution terms")
    scope = json.loads((ROOT / "release-scope.json").read_text())
    assets = {row["sha256"] for row in scope["static_wheel_files"]}
    if not assets or assets.intersection(files[n] for n in native):
        raise ValueError("Missing static inventory or exposed native file")
    evidence = {
        "version": VERSION,
        "wheel": path.name,
        "sha256": expected,
        "verified_files": len(files),
        "native": {n: files[n] for n in sorted(native)},
        "license": LICENSE,
        "license_sha256": files[license_path],
        "scope": "linux-server-execution-only",
    }
    if not approved(evidence):
        raise ValueError("Wheel outside approved execution scope")
    (ROOT / "numpy-server.json").write_text(json.dumps(evidence, indent=2))
    print("NUMPY VERIFIED", path.name, expected, len(files), len(native))
    print("NUMPY LICENSE", files[license_path])


if __name__ == "__main__":
    verify()
