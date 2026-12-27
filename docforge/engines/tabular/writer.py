import csv
from contextlib import ExitStack, contextmanager
from datetime import date, time, timedelta
from decimal import Decimal

from docforge.core.config import OUTPUT
from docforge.core.contracts import Artifact
from docforge.core.errors import limit, require


@contextmanager
def export(root, title, result, preview, include_csv):
    import openpyxl
    import xlsxwriter

    if result.status == "partial":
        title += "_partial"
    path = root / ("docforge_" + title + ".xlsx")
    sheets = {}
    counts = {}
    with ExitStack() as stack:
        if not preview:
            book = stack.enter_context(
                xlsxwriter.Workbook(
                    str(path),
                    {
                        "tmpdir": str(root),
                        "constant_memory": True,
                        "strings_to_formulas": False,
                        "strings_to_urls": False,
                    },
                )
            )
            head = book.add_format(
                {"bold": True, "font_color": "white", "bg_color": "#192D52"}
            )
            changed = book.add_format({"bg_color": "#FFE6A0"})
            blank = book.add_format({})
            dates = book.add_format({"num_format": "yyyy-mm-dd hh:mm:ss.000"})
            if include_csv:
                target = path.with_suffix(".csv")
                writer = csv.writer(
                    stack.enter_context(
                        target.open("w", newline="", encoding="utf-8-sig")
                    )
                )
                result.counts["escaped"] = 0

        def write(name, row):
            if preview:
                return
            if name not in sheets:
                sheets[name] = book.add_worksheet(name)
                sheets[name].freeze_panes(1, 0)
                sheets[name].set_column(0, len(row) - 1, 21)
                counts[name] = 0
            ws = sheets[name]
            i = counts[name]
            counts[name] += 1
            limit(i < 1048576)
            out = []
            for j, v in enumerate(row):
                style = (
                    head
                    if not i
                    else changed
                    if name == "Modified" and j >= 3
                    else None
                )
                if isinstance(v, Decimal):
                    v = format(v, "f")
                if type(v) is int and abs(v) >= 10**15:
                    v = str(v)
                if isinstance(v, str):
                    require(ws.write_string(i, j, v, style) == 0, "Shorten long cells.")
                    if (
                        include_csv
                        and name == "Combined"
                        and (
                            v.startswith(("\t", "\r", "\n"))
                            or v.lstrip(" \t\r\n\ufeff\u200b")
                            .lstrip()
                            .startswith(("=", "+", "-", "@"))
                        )
                    ):
                        result.counts["escaped"] += 1
                        v = "'" + v
                else:
                    if v is None and not j:
                        style = blank
                    if isinstance(v, (date, time, timedelta)):
                        style = dates
                    require(ws.write(i, j, v, style) == 0)
                out.append(v)
            if include_csv and name == "Combined":
                writer.writerow(out)

        yield write
    if preview or result.status == "rejected":
        return
    limit(path.stat().st_size + (target.stat().st_size if include_csv else 0) <= OUTPUT)
    verify = openpyxl.load_workbook(path, read_only=True)
    try:
        require(verify.sheetnames == list(sheets))
        for sheet in verify:
            require(sheet.max_row == counts[sheet.title])
    finally:
        verify.close()
    result.artifacts.append(
        Artifact(
            path,
            path.stat().st_size,
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
    )
    if include_csv:
        result.artifacts.append(Artifact(target, target.stat().st_size, "text/csv"))
