import re
from datetime import datetime
from decimal import Decimal, InvalidOperation

from docforge.core.errors import require

from .schema import empty

title = "cleaned"


def transform(value, o):
    if not isinstance(value, str):
        return value
    v = value.strip() if o.trim else value
    if o.collapse:
        v = " ".join(v.split())
    if o.case:
        v = {"Upper": v.upper, "Lower": v.lower, "Title": v.title}[o.case]()
    if v and o.date:
        v = datetime.strptime(v, o.date).date()
    if v and o.decimal:
        if not re.fullmatch(r"[+-]?\d+(" + re.escape(o.decimal) + r"\d+)?", v):
            raise ValueError
        v = Decimal(v.replace(",", "."))
    return v


def process(tables, names, o, r, write):
    require(
        set(o.columns).union(o.keys) <= set(names) and not (o.date and o.decimal),
        "Choose valid columns and one conversion.",
    )
    t = tables[0]
    write("Cleaned", names)
    write("Changes", ["Row", "Column", "Before", "After", "Reason"])
    stats = r.counts
    stats.update(changes=0, removed=0, invalid=0, kept=0)
    seen = {}

    def audit(n, k, a, b, reason):
        stats["changes"] += 1
        record = [n, k, a, b, reason]
        if stats["changes"] <= 5000:
            write("Changes", record)
        if len(r.preview) < 50:
            r.preview.append([str(x)[:200] for x in record])

    def prepare(row):
        changes = []
        for j, k in enumerate(names):
            if k in o.columns:
                before = row[j]
                try:
                    row[j] = transform(before, o)
                except (ValueError, InvalidOperation):
                    changes.append((k, before, before, "Invalid conversion · retained"))
                    continue
                if row[j] != before:
                    changes.append((k, before, row[j], "Selected formatting"))
        key = tuple((type(row[names.index(k)]), row[names.index(k)]) for k in o.keys)
        return key if key and not any(empty(x) for _, x in key) else None, changes

    if o.last:
        for n, row in t.data():
            key, _ = prepare(row)
            if key:
                seen[key] = n
    for n, row in t.data():
        key, changes = prepare(row)
        if o.blanks and all(map(empty, row)):
            audit(n, "Row", None, None, "Blank row removed")
        elif key and seen.setdefault(key, n) != n:
            audit(n, "Row", None, None, "Duplicate removed")
        else:
            write("Cleaned", row)
            stats["kept"] += 1
            for change in changes:
                stats["invalid"] += int(change[-1].startswith("Invalid"))
                audit(n, *change)
            continue
        stats["removed"] += 1
    if stats["changes"] > 5000:
        r.warnings.append("Changes shows the first 5,000 audit entries.")
    write("Summary", ["Measure", "Count"])
    for pair in stats.items():
        write("Summary", pair)
    for message in r.warnings:
        write("Summary", [message])
