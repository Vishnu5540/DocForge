import sys
from importlib.metadata import metadata
from pathlib import Path

for line in Path("requirements-dev.txt").read_text().splitlines():
    if ";" in line and sys.platform != "win32":
        continue
    name = line.split("==")[0]
    m = metadata(name)
    license = (
        m.get("License-Expression")
        or m.get("License")
        or ", ".join(x for x in m.get_all("Classifier", []) if x.startswith("License"))
    )
    print("NOTICE", name, m["Version"], (license or "REVIEW").splitlines()[0][:100])
