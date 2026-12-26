import subprocess
import sys
import time
from urllib.request import urlopen

proc = subprocess.Popen(
    [
        sys.executable,
        "-m",
        "streamlit",
        "run",
        "app.py",
        "--server.headless=true",
        "--server.address=127.0.0.1",
    ]
)
try:
    for _ in range(40):
        try:
            with urlopen("http://127.0.0.1:8501/_stcore/health", timeout=2) as response:
                assert response.status == 200
                print("Streamlit health OK")
                break
        except OSError:
            time.sleep(0.5)
    else:
        raise RuntimeError("Streamlit did not start")
    if sys.platform == "linux":
        from browser_smoke import check

        check()
finally:
    proc.terminate()
    proc.wait(timeout=10)
