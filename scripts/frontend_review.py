"""Read public declarations and notices without installing frontend packages."""

import json
import re
import tarfile
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote

import requests
from notice_texts import notices

local = threading.local()


def lookup(spec):
    name, _, version = spec.rpartition("@")
    assert re.fullmatch(r"(@[\w.-]+/)?[\w.-]+", name)
    assert re.fullmatch(r"[\w.+-]+", version)
    if not hasattr(local, "session"):
        local.session = requests.Session()
    url = f"https://registry.npmjs.org/{quote(name, safe='@')}/{version}"
    try:
        response = local.session.get(url, timeout=10, allow_redirects=False)
        response.raise_for_status()
        data = response.json()
        assert data["name"] == name and data["version"] == version
        value = data.get("license") or data.get("licenses")
        if isinstance(value, dict):
            value = value.get("type")
        try:
            status = notices(local.session, data, spec)
        except requests.RequestException:
            status = "UNAVAILABLE"
        return str(value or "UNDECLARED"), status
    except (requests.RequestException, tarfile.TarError, EOFError):
        return "UNAVAILABLE", "UNAVAILABLE"


if __name__ == "__main__":
    specs = Path("notices/streamlit/packages.txt").read_text().splitlines()
    with ThreadPoolExecutor(max_workers=4) as pool:
        result = dict(zip(specs, pool.map(lookup, specs), strict=True))
    for spec, (value, status) in result.items():
        print("DECLARATION", json.dumps([spec, value, status]))
        if spec in {"khroma@2.1.0", "stack-trace@0.0.9", "mapbox-gl@1.13.3"}:
            text = Path("wheel-review/frontend-texts") / (spec + ".txt")
            if text.exists():
                print("SPECIAL", spec, text.read_text(errors="replace")[:350])
    Path("wheel-review/frontend.json").write_text(json.dumps(result, indent=2))
    pinned = json.loads(Path("notices/streamlit/declarations.json").read_text())
    assert {k: pair[0] for k, pair in result.items()} == pinned
