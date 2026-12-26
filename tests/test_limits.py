import io
import time
from zipfile import ZIP_DEFLATED, ZipFile

import pytest

from docforge.core import jobs, storage
from docforge.core.contracts import Artifact, Clean, Combine, Compare, Source
from docforge.core.errors import ResourceLimitError, ValidationError
from docforge.core.validate import workbook


@pytest.mark.resource
def test_expiry_and_escape(tmp_path, monkeypatch):
    root = storage.reserve()
    try:
        other = tmp_path / "outside.csv"
        other.write_bytes(b"x")
        with pytest.raises(ValidationError):
            storage.retain(root, [Artifact(other, 1, "text/csv")])
        monkeypatch.setattr(storage, "OUTPUT", 0)
        item = root / "local.csv"
        item.write_bytes(b"\xef\xbb\xbf")
        with pytest.raises(ResourceLimitError):
            storage.retain(root, [Artifact(item, 3, "text/csv")])
        monkeypatch.setattr(storage, "OUTPUT", 3)
        monkeypatch.setattr(storage, "TTL", 0.02)
        storage.retain(root, [Artifact(item, 3, "text/csv")])
        for _ in range(100):
            if not root.exists():
                break
            time.sleep(0.02)
        assert not root.exists() and other.exists()
    finally:
        storage.discard(root)


@pytest.mark.resource
def test_memory(monkeypatch):
    monkeypatch.setattr(jobs, "memory", lambda: (451 * jobs.MIB, 0))
    with pytest.raises(ResourceLimitError):
        jobs.run([("a.csv", io.BytesIO())], [Source()], Combine())
    assert not jobs.slot.locked()


def test_ratio(tmp_path):
    path = tmp_path / "expanded.xlsx"
    with ZipFile(path, "w", ZIP_DEFLATED) as z:
        z.writestr("xl/workbook.xml", "x" * 1000000)
    with pytest.raises(ResourceLimitError):
        workbook(path, [0])


@pytest.mark.parametrize("bad", [b"a,b\n1", b"a\n\xff", b"a\n" + b"x" * 32768])
def test_rejection(bad):
    r = jobs.run([("a.csv", io.BytesIO(bad))], [Source()], Clean())
    assert r.status == "rejected" and not r.artifacts
    assert "Traceback" not in str(r.warnings) and not storage.active


def test_preview():
    data = [("a.csv", io.BytesIO(b"id,val\n01, A \n02,B"))]
    r = jobs.run(data, [Source()], Clean(("val",), trim=True), "preview")
    assert r.preview[0][:4] == ["2", "val", " A ", "A"] and not r.artifacts
    data.append(("b.csv", io.BytesIO(b"id,val\n02,B\n01,a")))
    opts = Compare(("id",), trim=True, fold=True)
    r = jobs.run(data, [Source()] * 2, opts, "preview")
    assert r.counts["Unchanged"] == 2 and not r.artifacts


@pytest.mark.resource
def test_business_jobs():
    from scripts.generate_fixtures import sample

    files = [("before.csv", sample(10000))]
    for opts in (Clean(("Team",), trim=True), Compare(("ID",))):
        if isinstance(opts, Compare):
            files.append(("after.csv", sample(10000, True)))
        result = jobs.run(files, [Source()] * len(files), opts)
        print(type(opts).__name__, result.metrics)
        assert result.status == "success"
        try:
            if isinstance(opts, Compare):
                assert result.counts["Modified"] == 1000
                assert result.counts["Unchanged"] == 9000
            else:
                assert result.counts["changes"] == 10000 and result.warnings
        finally:
            storage.discard(result.artifacts[0].path.parent)


def test_hostile_xml(tmp_path):
    from defusedxml.common import DTDForbidden

    path = tmp_path / "bad.xlsx"
    with ZipFile(path, "w") as z:
        z.writestr("xl/workbook.xml", "<!DOCTYPE root><root/>")
    with pytest.raises(DTDForbidden):
        workbook(path, [0])
    for xml in (
        '<Relationship TargetMode="External"/>',
        '<dimension ref="A1:ZZ999999"/>',
        '<sheetData><row r="2"/><row r="1"/></sheetData>',
    ):
        with ZipFile(path, "w") as z:
            z.writestr("xl/workbook.xml", xml)
            z.writestr("_rels/.rels", "<Relationships/>")
            z.writestr("[Content_Types].xml", "<Types/>")
        with pytest.raises(ValidationError):
            workbook(path, [0])


def test_source_and_option_invalidation():
    from docforge.core.session import invalidate

    data = [("source.csv", io.BytesIO(b"a\n1"))]
    left = {"signature": "a", "result": jobs.run(data, [Source()], Clean())}
    right = {"signature": "b", "result": jobs.run(data, [Source()], Combine())}
    a = left["result"].artifacts[0].path
    b = right["result"].artifacts[0].path
    try:
        assert a.parent != b.parent
        invalidate(left, "changed")
        assert not a.exists() and b.exists()
        invalidate(right, "b")
        assert right["result"].artifacts[0].path.exists()
    finally:
        invalidate(left, None)
        invalidate(right, None)
