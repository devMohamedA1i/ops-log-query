import json

from ops_log_query import filter_records, parse_ndjson, percentile, summarize
from ops_log_query.cli import main

LINES = (
    "\n".join(
        json.dumps(r)
        for r in [
            {"ts": 1, "level": "info", "service": "api", "ms": 10},
            {"ts": 2, "level": "error", "service": "api", "ms": 100},
            {"ts": 3, "level": "info", "service": "web", "ms": 30},
            {"ts": 4, "level": "error", "service": "web", "ms": 300},
        ]
    )
    + "\nnot json\n"
)


def test_parse_filter():
    records = parse_ndjson(LINES)
    assert len(records) == 5
    filtered = filter_records(records, ["level=error"])
    assert len(filtered) == 2
    assert records[-1]["_raw"] == "not json"


def test_percentile_and_group():
    assert percentile([10, 20, 30, 40], 50) == 25.0
    summary = summarize(parse_ndjson(LINES)[:4], group_field="service", value_field="ms")
    assert summary["api"]["count"] == 2
    assert summary["web"]["p95"] is not None


def test_cli(tmp_path, capsys):
    log = tmp_path / "app.ndjson"
    log.write_text(LINES)
    assert (
        main([str(log), "--where", "level=error", "--group-by", "service", "--format", "json"]) == 0
    )
    payload = json.loads(capsys.readouterr().out)
    assert payload["matched"] == 2
