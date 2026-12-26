from io import BytesIO
from zipfile import ZipFile

import openpyxl
import pytest

from docforge.core import jobs, storage
from docforge.core.contracts import Clean, Combine, Compare, InputFile, Source
from docforge.core.errors import (
    BusyError,
    ProcessingTimeoutError,
    ResourceLimitError,
    ValidationError,
)
from docforge.core.session import invalidate
from docforge.engines.tabular.reader import execute


def excel(value="002"):
    stream = BytesIO()
    book = openpyxl.Workbook()
    sheet = book.create_sheet("Sales")
    sheet.append(["Heading"])
    sheet.append(["ID", "Name"])
    sheet.append([value, "Zoë"])
    book.save(stream)
    return stream.getvalue()


def direct(root, data, o=None, sources=None, mode="process"):
    o = o or Combine()
    files = []
    for i, x in enumerate(data):
        kind = "xlsx" if isinstance(x, bytes) else "csv"
        path = root / f"{i}.{kind}"
        path.write_bytes(x if kind == "xlsx" else x.encode())
        files.append(InputFile(i, path.name, path, path.stat().st_size, kind))
    return execute(files, sources or [Source()] * len(files), o, mode)


def reopen(r):
    return openpyxl.load_workbook(r.artifacts[0].path)


def test_mixed(tmp_path):
    r = direct(
        tmp_path,
        ["\ufeffname;id\nLee;001", excel()],
        sources=[Source(delimiter=";"), Source("Sales", 2)],
    )
    b = reopen(r)
    assert b.sheetnames == ["Combined", "Summary", "Issues"]
    assert list(b["Combined"].values)[1:] == [
        ("Lee", "001", "0.csv", "CSV", 2),
        ("Zoë", "002", "1.xlsx", "Sales", 3),
    ]
    assert r.counts["rows"] == 2


def test_union(tmp_path):
    data = ["a\n1", "b\n2"]
    with pytest.raises(ValidationError):
        direct(tmp_path, data)
    r = direct(tmp_path, data, Combine(True))
    assert reopen(r)["Combined"]["B3"].value == "2"
    r = direct(tmp_path, ["a,A\nx,y"], sources=[Source(mapping=("A", "B"))])
    assert reopen(r)["Combined"]["B2"].value == "y"


@pytest.mark.parametrize(
    "bad", ["a,A\n1,2", "a\n1,2", "x\n\x00", '"open', "", excel("=1+2"), b"PKfake"]
)
def test_invalid(tmp_path, bad):
    with pytest.raises(ValidationError):
        direct(tmp_path, [bad])
    r = direct(tmp_path, ["id\n1", bad], Combine(partial=True))
    assert r.status == "partial" and r.counts["skipped"] == 1


def test_injection(tmp_path):
    values = ["=1", "+2", "-3", "@cmd", "\t@x", "  =4", "0001234567890123456789"]
    r = direct(tmp_path, ["id\n" + "\n".join(values)], Combine(csv=True))
    cells = reopen(r)["Combined"]["A"][1:]
    assert all(c.data_type == "s" for c in cells)
    assert [c.value for c in cells] == values
    assert r.counts["escaped"] == 6
    assert "'=1" in r.artifacts[1].path.read_text(encoding="utf-8-sig")


@pytest.mark.parametrize("last,expected", [(True, "B"), (False, "A")])
def test_clean(tmp_path, last, expected):
    data = "ID,Name\n001, a \n001, b \n, c \n, d \n,\n"
    r = direct(
        tmp_path, [data], Clean(("Name",), True, True, "Upper", True, ("ID",), last)
    )
    book = reopen(r)
    assert book["Cleaned"]["B2"].value == expected
    assert book["Cleaned"]["A2"].value == "001"
    assert r.counts["removed"] == 2 and r.counts["kept"] == 3
    assert book["Changes"].max_row == 6
    assert (tmp_path / "0.csv").read_text() == data


def test_formats(tmp_path):
    r = direct(tmp_path, ['a\n"1,25"\nbad'], Clean(("a",), decimal=","))
    assert reopen(r)["Cleaned"]["A2"].value == "1.25"
    assert r.counts["invalid"] == 1
    r = direct(tmp_path, ["d\n31/12/2020\n31/02/2020"], Clean(("d",), date="%d/%m/%Y"))
    assert reopen(r)["Cleaned"]["A2"].value.year == 2020
    assert r.counts["invalid"] == 1


def test_compare(tmp_path):
    data = [
        "id,k,x\n01,a,1\n02,b,5\n03,a,4\n,a,2",
        "ID,k,x,y\n02,b,6,A\n01,a,1.01,B\n04,c,2,C",
    ]
    r = direct(tmp_path, data, Compare(("id", "k"), tolerance=".02", unchanged=True))
    assert [
        r.counts[k] for k in ("Added", "Removed", "Modified", "Unchanged", "missing")
    ] == [1] * 5
    b = reopen(r)
    assert (
        b["Modified"]["E2"].value == "5"
        and b["Modified"]["F2"].fill.patternType == "solid"
    )
    assert b["Issues"].max_row == 3
    r = direct(tmp_path, ["x\n1\n1", "x\n1"], Compare(("x",)))
    assert r.status == "rejected" and not r.artifacts


def test_archive(tmp_path):
    for name in ["../x.xml", "xl/vbaProject.bin", "nested.zip", "CON.xml"]:
        stream = BytesIO()
        with ZipFile(stream, "w") as z:
            z.writestr(name, "<x/>")
        with pytest.raises(ValidationError):
            direct(tmp_path, [stream.getvalue()])


@pytest.mark.resource
def test_jobs():
    data = [("../a.csv", BytesIO(b"id,name\n001,Z"))]
    with jobs.slot, pytest.raises(BusyError):
        jobs.run(data, [Source()], Combine())
    with pytest.raises(ProcessingTimeoutError):
        jobs.run(data, [Source()], Combine(), timeout=0)
    with pytest.raises(ResourceLimitError):
        jobs.run(data * 101, [], Combine())
    with pytest.raises(ValidationError):
        jobs.run([("bad.exe", BytesIO())], [], Combine())
    assert not storage.active
    r = jobs.run(data, [Source()], Combine(), "inspect")
    assert r.preview[0]["sample"] == [["001", "Z"]]
    for i in range(2):
        r = jobs.run(data, [Source()], Combine())
        print("small", r.metrics)
        assert r.status == "success"
        state = {"result": r}
        invalidate({}, 1)
        assert r.artifacts[0].path.exists()
        invalidate(state, 2)
        assert not r.artifacts[0].path.exists()


@pytest.mark.resource
@pytest.mark.parametrize("batch", [True, False])
def test_capacity(batch):
    if batch:
        data = [("a.csv", BytesIO(b"id,name\n001,Z")) for _ in range(54)] + [
            ("b.xlsx", BytesIO(excel()))
        ]
        sources = [Source()] * 54 + [Source("Sales", 2)]
    else:
        data = [("big.csv", BytesIO(b"id,name\n" + b"001,Z\n" * 100000))]
        sources = [Source()]
    r = jobs.run(data, sources, Combine())
    print("batch", batch, r.metrics, r.warnings)
    assert r.status == "success"
    b = openpyxl.load_workbook(r.artifacts[0].path, read_only=True)
    assert b["Combined"].max_row == (56 if batch else 100001)
    b.close()
    storage.discard(r.artifacts[0].path.parent)
