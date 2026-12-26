"""Block release for license conflicts identified in the actual wheels."""

import json
from pathlib import Path

root = Path("wheel-review")
holds = []
for path in (root / "numpy").rglob("LICENSE.txt"):
    if "GPL-3.0-or-later WITH GCC-exception" in path.read_text(errors="replace"):
        holds.append("NumPy GCC runtime exception requires project review.")
if (root / "frontend.json").exists():
    frontend = json.loads((root / "frontend.json").read_text())
    gaps = [k for k, (_, s) in frontend.items() if s not in {"COLLECTED", "UPSTREAM"}]
    if gaps:
        holds.append(f"{len(gaps)} potential frontend notices need review.")
for row in json.loads((root / "inventory.json").read_text()):
    if row["runtime"] and any("msvcp140" in f[1].lower() for f in row["files"]):
        holds.append(f"Check VC runtime redistribution for {row['name']}.")
if holds:
    raise SystemExit("\n".join(holds))
