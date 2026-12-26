import csv
import re
from dataclasses import dataclass
from xml.etree.ElementTree import ParseError
from zipfile import BadZipFile

from defusedxml.common import DefusedXmlException

from docforge.core.config import CELLS, COLS, ROWS
from docforge.core.contracts import (
    Clean,
    Combine,
    Compare,
    InputFile,
    JobResult,
    Source,
)
from docforge.core.errors import ResourceLimitError, ValidationError, limit, require
from docforge.core.validate import workbook

from .schema import align, mapped


@dataclass
class Table:
    file: InputFile
    spec: Source
    sheets: tuple = ()
    names: tuple = ()
    count: int = 0

    def rows(self):
        f, s = self.file, self.spec
        if f.kind == "csv":
            require(
                s.encoding in ("utf-8-sig", "cp1252", "utf-16")
                and s.delimiter in (",", ";", "\t", "|")
            )
            with f.path.open("rb") as raw:
                require(
                    not raw.read(8).startswith((b"PK\x03\x04", b"%PDF-", b"\xd0\xcf")),
                    "Export a plain CSV or choose an XLSX file.",
                )
            csv.field_size_limit(32767)
            with f.path.open(encoding=s.encoding, newline="") as stream:
                self.sheets = ("CSV",)
                yield from csv.reader(stream, delimiter=s.delimiter, strict=True)
        else:
            import openpyxl

            with f.path.open("rb") as stream:
                book = openpyxl.load_workbook(stream, read_only=True, keep_links=False)
                try:
                    self.sheets = tuple(book.sheetnames)
                    limit(0 < len(self.sheets) <= 20)
                    require(
                        not s.sheet or s.sheet in self.sheets,
                        "Select an existing worksheet.",
                    )
                    sheet = book[s.sheet or self.sheets[0]]
                    sheet.reset_dimensions()
                    for row in sheet:
                        values = []
                        for cell in row:
                            require(
                                cell.data_type not in ("f", "e"),
                                "Replace formulas and error cells with values.",
                            )
                            v = cell.value
                            if (
                                type(v) is int
                                and v >= 0
                                and re.fullmatch("0{2,100}", cell.number_format or "")
                            ):
                                v = str(v).zfill(len(cell.number_format))
                            values.append(v)
                        yield values
                finally:
                    book.close()

    def records(self):
        require(1 <= self.spec.header <= 100)
        width = 0
        for n, row in enumerate(self.rows(), 1):
            limit(len(row) <= COLS)
            for value in row:
                if isinstance(value, str):
                    require(
                        len(value) <= 32767
                        and not re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", value),
                        "Remove binary data or control characters.",
                    )
            if n < self.spec.header:
                continue
            if n == self.spec.header:
                width = len(row)
                require(width > 0, "Choose a populated header row.")
                yield n, [str(x) if x is not None else "" for x in row]
            else:
                require(
                    len(row) == width
                    or not row
                    or self.file.kind == "xlsx"
                    and len(row) < width,
                    "Check delimiter and ragged rows or add missing headers.",
                )
                yield n, row + [None] * (width - len(row))
        require(width, "Select a header row within the file.")

    def data(self):
        rows = self.records()
        next(rows)
        yield from rows

    @property
    def sheet(self):
        return (
            self.spec.sheet
            if self.file.kind == "xlsx" and self.spec.sheet
            else self.sheets[0]
        )


def execute(files, sources, options, mode):
    from . import clean, combine, compare
    from .writer import export

    result = JobResult()
    tables = []
    budget = [0]
    rows = cells = 0
    require(
        len(files) == len(sources)
        and (
            isinstance(options, Combine)
            or len(files) == (1 if isinstance(options, Clean) else 2)
        )
    )
    for file, s in zip(files, sources):
        t = Table(file, s)
        try:
            if file.kind == "xlsx":
                workbook(file.path, budget)
            stream = t.records()
            _, header = next(stream)
            sample = []
            for n, row in stream:
                t.count += 1
                rows += 1
                cells += len(row)
                limit(rows <= ROWS and cells <= CELLS)
                if len(sample) < min(5, 100 // len(files)):
                    sample.append(
                        [str(v)[:100] if v is not None else None for v in row[:30]]
                    )
            if mode == "inspect":
                limit(sum(map(len, header)) <= 16000)
                result.preview.append(
                    {
                        "id": file.id,
                        "name": file.name,
                        "sheets": t.sheets,
                        "header": header,
                        "rows": t.count,
                        "sample": sample,
                    }
                )
            else:
                t.names = mapped(header, s)
            tables.append(t)
        except ResourceLimitError:
            raise
        except (
            ValidationError,
            ValueError,
            KeyError,
            UnicodeError,
            csv.Error,
            BadZipFile,
            ParseError,
            DefusedXmlException,
            EOFError,
            OSError,
        ) as exc:
            reason = (
                str(exc)
                if isinstance(exc, ValidationError)
                else "Check encoding, delimiter and file integrity."
            )
            if not isinstance(options, Combine) or not options.partial:
                raise ValidationError(f"File {file.id + 1}. " + reason) from None
            result.status = "partial"
            result.warnings.append(file.name + " · " + reason)
    require(tables, "No valid files remain. Check the source files.")
    result.counts.update(
        files=len(tables),
        skipped=len(files) - len(tables),
        rows=sum(t.count for t in tables),
    )
    if mode == "inspect":
        return result
    names = align(
        tables, getattr(options, "union", True) or isinstance(options, Compare)
    )
    engine = {Combine: combine, Clean: clean, Compare: compare}[type(options)]
    with export(
        files[0].path.parent,
        engine.title,
        result,
        mode == "preview",
        getattr(options, "csv", False),
    ) as write:
        engine.process(tables, names, options, result, write)
    return result
