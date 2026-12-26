from datetime import datetime
from decimal import Decimal, DecimalException, InvalidOperation

from docforge.core.errors import require

from .schema import empty, unique

title = "comparison"


def process(tables, names, o, r, write):
    left, right = tables
    common = set(left.names) & set(right.names)
    require(
        o.keys and set(o.keys) <= common, "Choose matching key columns in both files."
    )
    try:
        tol = Decimal(o.tolerance or "0")
        require(tol.is_finite() and tol >= 0, "Choose a nonnegative tolerance.")
    except InvalidOperation:
        require(False, "Enter a numeric tolerance.")

    def normalize(v):
        if isinstance(v, str):
            if o.trim:
                v = v.strip()
            if o.fold:
                v = v.casefold()
            if o.date:
                try:
                    return datetime.strptime(v, o.date).date()
                except ValueError:
                    pass
        return v

    def equal(a, b):
        a, b = normalize(a), normalize(b)
        if (
            o.tolerance
            and type(a) in (int, float, str)
            and type(b) in (int, float, str)
        ):
            try:
                x, y = Decimal(str(a)), Decimal(str(b))
                if x.is_finite() and y.is_finite():
                    return abs(x - y) <= tol
            except DecimalException:
                pass
        return type(a) == type(b) and a == b

    stats = r.counts
    stats.update(Added=0, Removed=0, Modified=0, Unchanged=0, missing=0, duplicates=0)
    write("Overview", ["Measure", "Count"])
    for status in ["Added", "Removed"] + (["Unchanged"] if o.unchanged else []):
        write(status, [unique(names, "Status")] + names)
    write("Modified", ["Status", "Old row", "New row", "Column", "Before", "After"])
    write("Issues", ["Source", "Row", "Issue"])

    def issue(t, n, why):
        record = [t.file.name, n, why]
        write("Issues", record)
        if len(r.preview) < 50:
            r.preview.append(record)

    def indexed(t):
        seen = set()
        for k in names:
            if k not in t.names:
                r.warnings.append(f"File {t.file.id + 1} lacks column {k[:100]}")
                issue(t, None, "Missing column · " + k)
        for n, row in t.data():
            record = dict(zip(t.names, row))
            values = [record[k] for k in o.keys]
            if any(map(empty, values)):
                stats["missing"] += 1
                issue(t, n, "Missing key")
                continue
            if o.normalize_keys:
                values = list(map(normalize, values))
            key = tuple((type(x), x) for x in values)
            if key in seen:
                stats["duplicates"] += 1
                issue(t, n, "Duplicate key")
                continue
            seen.add(key)
            yield key, (n, record)

    def count(status, row):
        stats[status] += 1
        if status != "Unchanged" or o.unchanged:
            write(status, [status] + [row.get(k) for k in names])

    old = dict(indexed(left))
    for key, (n, row) in indexed(right):
        if key not in old:
            count("Added", row)
            continue
        m, before = old.pop(key)
        changed = False
        for k in names:
            if k in common and k not in o.keys and not equal(before[k], row[k]):
                changed = True
                write("Modified", ["Modified", m, n, k, before[k], row[k]])
        if changed:
            stats["Modified"] += 1
        else:
            count("Unchanged", row)
    for _, row in old.values():
        count("Removed", row)
    for pair in stats.items():
        write("Overview", pair)
    if stats["duplicates"]:
        for key in ("Added", "Removed", "Modified", "Unchanged"):
            del stats[key]
        r.status = "rejected"
        r.warnings.append(
            "Duplicate keys found. Add another key column before exporting."
        )
