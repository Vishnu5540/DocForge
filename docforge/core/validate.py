import re
import stat
from zipfile import ZipFile

from defusedxml.ElementTree import iterparse

from .config import COLS, MIB, ROWS, TEMP
from .errors import limit, require


def workbook(path, budget):
    from openpyxl.utils import range_boundaries

    with path.open("rb") as raw:
        require(raw.read(4) == b"PK\x03\x04", "Export a fresh XLSX workbook.")
    with ZipFile(path) as z:
        names = set()
        total = 0
        limit(len(z.filelist) <= 10000)
        for entry in z.filelist:
            name = entry.filename.casefold()
            require(
                name not in names
                and not entry.flag_bits & 1
                and not stat.S_ISLNK(entry.external_attr >> 16)
            )
            names.add(name)
            require(
                not re.search(
                    r"[:\\]|(^|/)(\.\.?|con|prn|aux|nul|com\d|lpt\d)([./]|$)", name
                )
                and not name.startswith("/")
            )
            require(
                name.endswith((".xml", ".rels", "/"))
                and not any(
                    k in name
                    for k in ("vbaproject", "externallinks", "activex", "embeddings")
                )
            )
            limit(entry.file_size <= 500 * max(entry.compress_size, 1))
            size = 0
            with z.open(entry) as stream:
                while chunk := stream.read(65536):
                    size += len(chunk)
                    total += len(chunk)
                    budget[0] += len(chunk)
                    limit(total <= 150 * MIB and budget[0] <= TEMP)
            require(size == entry.file_size)
            if entry.is_dir():
                continue
            previous_row = column = 0
            cell_row = None
            with z.open(entry) as stream:
                for _, e in iterparse(stream, events=("end",), forbid_dtd=True):
                    tag = e.tag.split("}")[-1]
                    require(
                        tag not in ("mergeCell", "externalReference", "oleObject", "f")
                        and e.get("TargetMode", "").lower() != "external"
                        and "macro" not in e.get("ContentType", "").lower(),
                        "Remove formulas, links, merged cells and active content. Paste values into a fresh workbook.",
                    )
                    if tag == "dimension" and e.get("ref"):
                        a, b, c, d = range_boundaries(e.get("ref"))
                        require(all((a, b, c, d)))
                        require(1 <= a <= c <= COLS and 1 <= b <= d <= ROWS + 100)
                    if tag == "c":
                        ref = e.get("r")
                        if ref:
                            require(re.fullmatch(r"[A-Za-z]{1,3}[1-9][0-9]{0,6}", ref))
                            x, y, _, _ = range_boundaries(ref)
                            require(x > column and cell_row in (None, y))
                            column, cell_row = x, y
                        else:
                            column += 1
                        limit(column <= COLS)
                    if tag == "row":
                        row = int(e.get("r", previous_row + 1))
                        limit(previous_row < row <= ROWS + 100)
                        require(cell_row in (None, row))
                        previous_row = row
                        column, cell_row = 0, None
                    e.clear()
        require({"[content_types].xml", "xl/workbook.xml", "_rels/.rels"} <= names)
