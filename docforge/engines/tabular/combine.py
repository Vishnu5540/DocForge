from docforge.core.errors import limit

from .schema import unique

title = "combined"


def process(tables, names, o, r, write):
    limit(len(names) * r.counts["rows"] <= 2000000)
    trace = [unique(names, x) for x in ("Source file", "Source sheet", "Source row")]
    write("Combined", names + trace)
    for t in tables:
        for n, row in t.data():
            record = dict(zip(t.names, row))
            write(
                "Combined", [record.get(k) for k in names] + [t.file.name, t.sheet, n]
            )
    write("Summary", ["Measure", "Count"])
    write("Summary", ["Status", r.status])
    for pair in r.counts.items():
        write("Summary", pair)
    write("Issues", ["Skipped files"])
    for issue in r.warnings:
        write("Issues", [issue])
