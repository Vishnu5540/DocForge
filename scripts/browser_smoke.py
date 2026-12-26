"""Use the hosted Ubuntu runner's ChromeDriver on loopback only."""

import subprocess
import time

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
        requests.delete(url, timeout=10)
    finally:
        driver.terminate()
        driver.wait(timeout=10)
