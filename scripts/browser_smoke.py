"""Use the hosted Ubuntu runner's ChromeDriver on loopback only."""

import json
import subprocess
import time
from pathlib import Path

import requests


def check():
    url = "http://127.0.0.1:9515/session"
    driver = subprocess.Popen(["chromedriver", "--port=9515"])
    try:
        args = ["--headless", "--disable-dev-shm-usage"]
        caps = {"alwaysMatch": {"goog:chromeOptions": {"args": args}}}
        for _ in range(30):
            try:
                reply = requests.post(url, json={"capabilities": caps}, timeout=20)
                reply.raise_for_status()
                break
            except requests.ConnectionError:
                time.sleep(0.2)
        else:
            raise RuntimeError("Driver unavailable")
        url += "/" + reply.json()["value"]["sessionId"]

        def post(path, body):
            res = requests.post(url + path, json=body, timeout=15)
            res.raise_for_status()
            return res.json()["value"]

        post("/url", {"url": "http://127.0.0.1:8501"})
        for width in (1280, 390):
            post("/window/rect", {"width": width, "height": 850})
            for _ in range(60):
                script = "return document.body.innerText"
                text = post("/execute/sync", {"script": script, "args": []})
                if "Compare & Reconcile Excel" in text:
                    break
                time.sleep(0.25)
            assert "Clean Excel" in text and "Combine Excel & CSV" in text
            print("Rendered home at requested window width", width)
        # Record only loopback static asset paths from real browser requests.
        observations = {}

        def collect():
            return post(
                "/execute/sync",
                {
                    "script": (
                        "return [...new Set(performance.getEntriesByType('resource')"
                        ".map(e => new URL(e.name))"
                        ".filter(u => u.origin === location.origin && "
                        "u.pathname.startsWith('/static/'))"
                        ".map(u => u.pathname))].sort()"
                    ),
                    "args": [],
                },
            )

        observations["Home"] = collect()
        for name in ("Combine Excel & CSV", "Clean Excel", "Compare & Reconcile Excel"):
            post("/url", {"url": "http://127.0.0.1:8501"})
            for _ in range(60):
                clicked = post(
                    "/execute/sync",
                    {
                        "script": (
                            "const b = [...document.querySelectorAll('button')]"
                            ".find(e => e.innerText.trim() === arguments[0]);"
                            "if (!b) return false; b.click(); return true;"
                        ),
                        "args": ["Open " + name],
                    },
                )
                if clicked:
                    break
                time.sleep(0.25)
            else:
                raise RuntimeError("Workflow button not found: " + name)
            for _ in range(60):
                text = post(
                    "/execute/sync",
                    {"script": "return document.body.innerText", "args": []},
                )
                if "Add files" in text and "Reset workspace" in text:
                    break
                time.sleep(0.25)
            else:
                raise RuntimeError("Workflow did not render: " + name)
            time.sleep(0.5)
            observations[name] = collect()
        root = Path("wheel-review")
        root.mkdir(exist_ok=True)
        (root / "browser-assets.json").write_text(json.dumps(observations, indent=2))
        requests.delete(url, timeout=10)
    finally:
        driver.terminate()
        driver.wait(timeout=10)
