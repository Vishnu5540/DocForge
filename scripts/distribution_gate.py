"""Block release for license conflicts identified in the actual wheels."""

import json
import sys
from pathlib import Path

from verify_numpy import approved

root = Path("wheel-review")
holds = []
if sys.platform == "linux":
    proof = root / "numpy-server.json"
    if not proof.is_file() or not approved(json.loads(proof.read_text())):
        holds.append("Linux server NumPy exception lacks verified evidence.")
    if not (root / "frontend.json").exists():
        holds.append("Missing Linux frontend review.")
else:
    holds.append("No NumPy redistribution exception for Windows bundles.")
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
