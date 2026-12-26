"""Fetch public license declarations only. No npm installs or lifecycle hooks."""

import json
import re
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote

import requests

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
        return str(value or "UNDECLARED")
    except requests.RequestException:
        return "UNAVAILABLE"


if __name__ == "__main__":
    specs = Path("notices/streamlit/packages.txt").read_text().splitlines()
    with ThreadPoolExecutor(max_workers=4) as pool:
        result = dict(zip(specs, pool.map(lookup, specs), strict=True))
    for spec, value in result.items():
        print("DECLARATION", json.dumps([spec, value]))
    Path("wheel-review/frontend.json").write_text(json.dumps(result, indent=2))
    assert "UNAVAILABLE" not in result.values()
