"""NDJSON log filtering, grouping, and percentile aggregation."""

from __future__ import annotations

import json
import math
from collections import Counter, defaultdict


def parse_ndjson(text):
    records = []
    for line in str(text).splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        try:
            value = json.loads(stripped)
        except Exception:
            records.append({"_raw": stripped})
            continue
        records.append(value if isinstance(value, dict) else {"_value": value})
    return records


def _matches(record, condition):
    key, _, expected = condition.partition("=")
    actual = record.get(key.strip())
    return str(actual) == expected.strip()


def filter_records(records, clauses=(), since=None, until=None, time_field="ts"):
    out = []
    for record in records or []:
        if any(not _matches(record, clause) for clause in clauses or ()):
            continue
        stamp = record.get(time_field)
        if since is not None and not (isinstance(stamp, (int, float)) and stamp >= since):
            if isinstance(stamp, str) and stamp < str(since):
                continue
            if not isinstance(stamp, str):
                continue
        if until is not None and not (isinstance(stamp, (int, float)) and stamp <= until):
            if isinstance(stamp, str) and stamp > str(until):
                continue
            if not isinstance(stamp, str):
                continue
        out.append(record)
    return out


def percentile(values, pct):
    ordered = sorted(float(v) for v in values or [])
    if not ordered:
        return None
    if pct <= 0:
        return ordered[0]
    if pct >= 100:
        return ordered[-1]
    rank = (pct / 100) * (len(ordered) - 1)
    low = math.floor(rank)
    high = math.ceil(rank)
    if low == high:
        return round(ordered[int(rank)], 4)
    weight = rank - low
    return round(ordered[low] * (1 - weight) + ordered[high] * weight, 4)


def summarize(records, group_field=None, value_field=None):
    groups = defaultdict(list)
    if group_field:
        for record in records or []:
            groups[str(record.get(group_field, ""))].append(record)
    else:
        groups[""] = list(records or [])
    out = {}
    for key, items in groups.items():
        entry = {"count": len(items)}
        if value_field:
            vals = [r[value_field] for r in items if isinstance(r.get(value_field), (int, float))]
            entry["p50"] = percentile(vals, 50)
            entry["p95"] = percentile(vals, 95)
            entry["p99"] = percentile(vals, 99)
            entry["sum"] = round(sum(vals), 4) if vals else 0
        out[key] = entry
    return out


def level_counts(records):
    return dict(Counter(str(r.get("level", "")) for r in records or []))
