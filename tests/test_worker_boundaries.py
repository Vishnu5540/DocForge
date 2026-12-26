import io
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from threading import Event

import psutil
import pytest

from docforge.core import jobs, resources, storage
from docforge.core.contracts import Combine, Source
from docforge.core.errors import BusyError, ProcessingTimeoutError, ResourceLimitError

pytestmark = pytest.mark.resource


def submit(stream):
    return jobs.run([("data.csv", stream)], [Source()], Combine())


def test_real_contention():
    entered, release = Event(), Event()

    class HeldInput(io.BytesIO):
        def read(self, size=-1):
            entered.set()
            assert release.wait(10)
            return super().read(size)

    with ThreadPoolExecutor(max_workers=1) as pool:
        first = pool.submit(submit, HeldInput(b"id\nA"))
        try:
            assert entered.wait(10)
            with pytest.raises(BusyError):
                submit(io.BytesIO(b"id\nB"))
        finally:
            release.set()
        result = first.result(timeout=30)
    assert result.status == "success"
    root = result.artifacts[0].path.parent
    timer = storage.timers[root]
    storage.discard(root)
    timer.join(2)
    assert not timer.is_alive() and root not in storage.timers


def test_locked_cleanup(monkeypatch):
    root = storage.reserve()
    real = storage.rmtree

    def denied(path):
        raise PermissionError

    monkeypatch.setattr(storage, "rmtree", denied)
    storage.discard(root)
    assert root in storage.active and root in storage.timers
    monkeypatch.setattr(storage, "rmtree", real)
    storage.discard(root)
    assert not root.exists() and root not in storage.active


@pytest.mark.parametrize("cause", ["timeout", "rss", "crash"])
def test_child_is_reaped(monkeypatch, cause):
    original = subprocess.Popen
    children = []

    def spawn(args, **kwargs):
        code = "import time; time.sleep(30)"
        if cause == "crash":
            code = "raise RuntimeError('private test data')"
        child = original([sys.executable, "-c", code], **kwargs)
        children.append(child)
        return child

    def check():
        if children and cause == "rss":
            raise ResourceLimitError("Memory cap")
        return 0, 0

    monkeypatch.setattr(jobs.subprocess, "Popen", spawn)
    monkeypatch.setattr(jobs, "memory", check)
    data = [("a.csv", io.BytesIO(b"a\n1"))]
    if cause == "crash":
        result = jobs.run(data, [Source()], Combine())
        assert result.status == "failed" and "private" not in str(result)
    else:
        error = ProcessingTimeoutError if cause == "timeout" else ResourceLimitError
        with pytest.raises(error):
            jobs.run(data, [Source()], Combine(), timeout=1)
    assert children[0].returncode is not None
    assert not psutil.pid_exists(children[0].pid)
    assert not jobs.slot.locked() and not storage.active


def test_hard_rss(monkeypatch):
    class Simulated:
        rss = 550 * jobs.MIB

        def memory_info(self):
            return self

        def children(self, recursive):
            return []

    monkeypatch.setattr(resources.psutil, "Process", Simulated)
    with pytest.raises(ResourceLimitError):
        resources.memory()
