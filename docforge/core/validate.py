import re
import stat
from zipfile import ZipFile

from defusedxml.ElementTree import iterparse

from .config import COLS, MIB, ROWS, TEMP
from .errors import limit, require


def workbook(path, budget):
    from openpyxl.utils import range_boundaries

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
            previous_row = 0
            with z.open(entry) as stream:
                for _, e in iterparse(stream, events=("end",), forbid_dtd=True):
                    tag = e.tag.split("}")[-1]
                    require(
                        tag not in ("mergeCell", "externalReference", "oleObject", "f")
                        and e.get("TargetMode", "").lower() != "external"
                        and "macro" not in e.get("ContentType", "").lower(),
                        "Remove formulas, links, merged cells and active content. Paste values into a fresh workbook.",
                    )
                    if tag in ("dimension", "c") and (
                        ref := e.get("ref" if tag == "dimension" else "r")
                    ):
                        a, b, c, d = range_boundaries(ref)
                        require(1 <= a <= c <= COLS and 1 <= b <= d <= ROWS + 100)
                    if tag == "row":
                        row = int(e.get("r", previous_row + 1))
                        limit(previous_row < row <= ROWS + 100)
                        previous_row = row
                    e.clear()
        require({"[content_types].xml", "xl/workbook.xml", "_rels/.rels"} <= names)
