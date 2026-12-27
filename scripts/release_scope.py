"""Inventory installed/observed assets; do not infer absence or legal clearance."""

import hashlib
import json
import re
from collections import Counter
from importlib.metadata import distribution
from pathlib import Path

ROOT = Path("wheel-review")
SOURCEMAP_PACKAGE = re.compile(
    r"node_modules/(?:\.pnpm/[^/]+/node_modules/)?(@[^/]+/[^/]+|[^/]+)"
)
IMAGE_MATH = re.compile(r"\b(?:ImageMath|_imagingmath)\b")


def write_report():
    inventory = json.loads((ROOT / "inventory.json").read_text())
    native = [
        {"package": row["name"], "version": row["version"], "path": path, "sha256": sha}
        for row in inventory
        if row["runtime"]
        for kind, path, sha in row["files"]
        if kind == "native"
    ]
    dist = distribution("streamlit")
    static = []
    map_packages = set()
    maps = 0
    references = []
    for item in dist.files or []:
        path = Path(str(item))
        if path.parts[:2] != ("streamlit", "static"):
            continue
        data = Path(dist.locate_file(item)).read_bytes()
        static.append(
            {
                "path": path.as_posix(),
                "bytes": len(data),
                "sha256": hashlib.sha256(data).hexdigest(),
            }
        )
        if path.suffix == ".map" and len(data) <= 40 * 1024**2:
            maps += 1
            for source in json.loads(data).get("sources", []):
                map_packages.update(SOURCEMAP_PACKAGE.findall(source))
    for row in inventory:
        if not row["runtime"] or row["name"] == "pillow":
            continue
        package = distribution(row["name"])
        for item in package.files or []:
            path = Path(str(item))
            if path.suffix != ".py" or ".." in path.parts:
                continue
            source = Path(package.locate_file(item))
            if source.stat().st_size > 5 * 1024**2:
                continue
            for number, line in enumerate(
                source.read_text(errors="replace").splitlines(), 1
            ):
                if IMAGE_MATH.search(line):
                    references.append([row["name"], path.as_posix(), number])
    direct = []
    for source in [Path("app.py"), *Path("docforge").rglob("*.py")]:
        for number, line in enumerate(source.read_text().splitlines(), 1):
            if IMAGE_MATH.search(line):
                direct.append([source.as_posix(), number])
    review = ROOT / "frontend.json"
    candidates = []
    if review.exists():
        statuses = json.loads(review.read_text())
        prior = (
            Path("notices/streamlit/task003-candidates.txt").read_text().splitlines()
        )
        for spec in prior:
            declaration, status = statuses[spec]
            name = spec.rsplit("@", 1)[0]
            candidates.append(
                {
                    "spec": spec,
                    "declared": declaration,
                    "notice_status": status,
                    "sourcemap_name_match": name in map_packages,
                    "exclusion_proven": False,
                }
            )
    observed = ROOT / "browser-assets.json"
    report = {
        "streamlit": dist.version,
        "static_wheel_files": static,
        "native_runtime_files": native,
        "browser_observations": json.loads(observed.read_text())
        if observed.exists()
        else None,
        "source_maps_parsed": maps,
        "sourcemap_package_names": sorted(map_packages),
        "prior_58_candidates": candidates,
        "direct_project_imagemath_references": direct,
        "dependency_imagemath_references": references,
        "limitations": (
            "Static matches are not call-graph proof; no exploit executed. "
            "Browser samples are empty-workspace journeys, not exhaustive. "
            "Absent source-map names do not prove exclusion or exact versions. "
            "Native files are installed server/Windows inventory, not browser delivery."
        ),
    }
    (ROOT / "release-scope.json").write_text(json.dumps(report, indent=2))
    print("SCOPE static wheel files", len(static), "source maps", maps)
    print(
        "SCOPE static extensions", dict(Counter(Path(a["path"]).suffix for a in static))
    )
    print("SCOPE native runtime counts", dict(Counter(a["package"] for a in native)))
    print(
        "SCOPE candidate status", dict(Counter(c["notice_status"] for c in candidates))
    )
    for c in candidates:
        print("CANDIDATE", json.dumps(c, sort_keys=True))
    print("IMAGEMATH project references", json.dumps(direct))
    print("IMAGEMATH dependency references", json.dumps(references))
    if report["browser_observations"] is not None:
        for page, assets in report["browser_observations"].items():
            print("BROWSER", page, len(assets))


if __name__ == "__main__":
    write_report()
