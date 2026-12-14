# ops-log-query

Fast CLI query/aggregation engine for NDJSON logs with filters, group-by, and p50/p95/p99 stats.
Written in Python for DevOps, observability, and release operations, it runs locally and its test suite is fully testable offline.

## Problem

Incident triage starts with ad-hoc log questions: how many errors, how slow is the p95, which service? This tool answers them directly from NDJSON files.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Filter and group:

```bash
ops-log-query app.ndjson --where level=error --group-by service --value ms
```

3. Stream from stdin as JSON:

```bash
cat app.ndjson | ops-log-query --where service=api --format json
```

## Architecture

Lines parse as JSON objects (non-JSON lines are kept as `_raw`). Filters support repeated `KEY=VALUE` clauses plus numeric `ts` since/until bounds. Summaries group by a field and compute count plus interpolated p50/p95/p99 and sum for a numeric field.

## Usage

```python
from ops_log_query import filter_records, parse_ndjson, summarize

records = filter_records(parse_ndjson(text), ["level=error"])
print(summarize(records, group_field="service", value_field="ms"))
```

CLI flags: positional `input`, repeated `--where`, `--group-by`, `--value`, `--since`, `--until`, and `--format {text,json}`.

## License

Apache-2.0. See [LICENSE](LICENSE).
