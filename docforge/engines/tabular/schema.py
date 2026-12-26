from docforge.core.errors import require, limit


def norm(value):
    return " ".join(value.split()).casefold()


def mapped(header, spec):
    result = list(spec.mapping or header)
    require(
        len(result) == len(header)
        and all(norm(x) for x in result)
        and len(set(map(norm, result))) == len(result),
        "Give each blank or duplicate column a unique mapping.",
    )
    return result


def align(tables, union):
    labels = {}
    for table in tables:
        keys = list(map(norm, table.names))
        require(
            union or not labels or set(labels) == set(keys),
            "Match the headers or explicitly choose union.",
        )
        for k, v in zip(keys, table.names):
            labels.setdefault(k, v)
    limit(len(labels) <= 200)
    for table in tables:
        table.names = [labels[norm(v)] for v in table.names]
    return list(labels.values())


def unique(names, label):
    while norm(label) in set(map(norm, names)):
        label = "_" + label
    return label


def empty(value):
    return value is None or isinstance(value, str) and not value.strip()
