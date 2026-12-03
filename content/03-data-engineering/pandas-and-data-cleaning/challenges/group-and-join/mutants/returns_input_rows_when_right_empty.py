"""Group-by and left join, written by hand. See starter.py for the contract."""

AGGS = {
    "sum": sum,
    "count": len,
    "mean": lambda values: sum(values) / len(values) if values else None,
    "min": lambda values: min(values, default=None),
    "max": lambda values: max(values, default=None),
}


def group_aggregate(rows, key, column, agg):
    if agg not in AGGS or key == agg:
        raise ValueError(f"bad aggregation: {agg!r}")
    groups = {}
    for row in rows:
        k, v = row[key], row[column]
        if k is None:
            continue
        values = groups.setdefault(k, [])
        if v is not None:
            values.append(v)
    return [{key: k, agg: AGGS[agg](groups[k])} for k in sorted(groups)]


def left_join(left, right, on):
    index = {}
    for row in right:
        index.setdefault(row[on], []).append(row)
    keys = [row[on] for row in left]

    left_cols = [c for c in left[0] if c != on] if left else []
    right_cols = [c for c in right[0] if c != on] if right else []
    shared = set(left_cols) & set(right_cols)
    left_names = {c: f"{c}_x" if c in shared else c for c in left_cols}
    right_names = {c: f"{c}_y" if c in shared else c for c in right_cols}
    names = [on, *left_names.values(), *right_names.values()]
    if len(set(names)) != len(names):
        raise ValueError("output column names clash")

    if not right:
        return list(left)
    result = []
    for row, k in zip(left, keys):
        for match in index.get(k, [None]):
            out = {on: k}
            for c, name in left_names.items():
                out[name] = row[c]
            for c, name in right_names.items():
                out[name] = None if match is None else match[c]
            result.append(out)
    return result
