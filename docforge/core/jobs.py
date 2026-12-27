import json
import subprocess
import sys
import time
import uuid
from dataclasses import asdict
from pathlib import Path
from threading import Lock

import psutil

from . import storage
from .config import MIB, TEMP
from .contracts import Artifact, JobResult
from .errors import BusyError, ProcessingTimeoutError, ValidationError, limit
from .names import safe
from .resources import memory

slot = Lock()


def terminate(proc):
    if proc.poll() is not None:
        return
    children = []
    try:
        children = psutil.Process(proc.pid).children(recursive=True)
    except psutil.NoSuchProcess:
        pass
    finally:
        proc.kill()
        proc.wait()
    for child in children:
        try:
            child.kill()
        except psutil.NoSuchProcess:
            pass
    if children:
        psutil.wait_procs(children, timeout=2)


def run(uploads, sources, options, mode="process", timeout=None):
    if not slot.acquire(False):
        raise BusyError("Another job is running. Retry shortly.")
    root = proc = None
    keep = False
    start = time.monotonic()
    deadline = timeout if timeout is not None else 120 if mode == "process" else 30

    def check_time():
        if time.monotonic() - start > deadline:
            raise ProcessingTimeoutError("Time limit reached. Try a smaller file.")

    try:
        limit(0 < len(uploads) <= 100)
        baseline, cgroup = memory()
        limit(baseline < 450 * MIB)
        root = storage.reserve()
        files = []
        total = 0
        for index, (name, stream) in enumerate(uploads):
            name = safe(name, index)
            kind = name.split(".")[-1]
            path = root / f"{index}.{kind}"
            stream.seek(0)
            with path.open("wb") as out:
                while chunk := stream.read(65536):
                    check_time()
                    total += len(chunk)
                    out.write(chunk)
                    limit(
                        total <= 50 * MIB
                        and out.tell() <= (10 if kind == "xlsx" else 25) * MIB
                    )
            stream.seek(0)
            files.append(
                {
                    "id": index,
                    "name": name,
                    "path": str(path),
                    "size": path.stat().st_size,
                    "kind": kind,
                }
            )
        request = json.dumps(
            [
                files,
                [asdict(s) for s in sources],
                type(options).__name__,
                asdict(options),
                mode,
            ]
        )
        limit(len(request) <= 2 * MIB)
        (root / "request").write_text(request)
        check_time()
        proc = subprocess.Popen(
            [sys.executable, "-m", "docforge.core.worker", str(root)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        peak = baseline
        disk = 0
        while True:
            finished = proc.poll() is not None
            check_time()
            rss, used = memory()
            peak = max(peak, rss)
            cgroup = max(cgroup, used)
            try:
                disk = max(disk, sum(p.stat().st_size for p in root.iterdir()))
            except FileNotFoundError:
                pass
            limit(disk <= TEMP)
            if finished:
                break
            time.sleep(0.04)
        if proc.returncode:
            raise ChildProcessError
        response = root / "response"
        limit(response.stat().st_size <= 2 * MIB)
        data = json.loads(response.read_text())
        items = [
            Artifact(Path(a["path"]), a["size"], a["mime"])
            for a in data.pop("artifacts")
        ]
        result = JobResult(**data, artifacts=items)
        result.metrics = {
            "baseline": baseline,
            "peak": peak,
            "cgroup": cgroup,
            "disk": disk,
            "seconds": round(time.monotonic() - start, 3),
            "output": sum(a.size for a in items),
        }
        if items:
            storage.retain(root, items)
            for p in root.iterdir():
                if p not in [a.path for a in items]:
                    p.unlink()
            keep = True
        return result
    except ValidationError:
        raise
    except Exception:  # noqa: BLE001 - sanitize unexpected faults at the process boundary
        return JobResult(
            "failed",
            warnings=[
                "Retry with a smaller export. Reference " + uuid.uuid4().hex[:10]
            ],
        )
    finally:
        try:
            if proc is not None:
                terminate(proc)
        finally:
            try:
                if root and not keep:
                    storage.discard(root)
            finally:
                slot.release()
