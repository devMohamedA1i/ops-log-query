"""CLI for ops-log-query."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import filter_records, parse_ndjson, summarize


def build_parser():
    p = argparse.ArgumentParser(prog="ops-log-query", description="Query NDJSON logs.")
    p.add_argument("input", nargs="?", default="-", help="NDJSON file, or - for stdin")
    p.add_argument("--where", action="append", default=[], metavar="KEY=VALUE")
    p.add_argument("--group-by", default=None)
    p.add_argument("--value", default=None, help="numeric field for p50/p95/p99 stats")
    p.add_argument("--since", type=float)
    p.add_argument("--until", type=float)
    p.add_argument("--format", choices=["text", "json"], default="text")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        text = (
            sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8")
        )
        records = parse_ndjson(text)
        filtered = filter_records(records, args.where, since=args.since, until=args.until)
        summary = summarize(filtered, group_field=args.group_by, value_field=args.value)
        if args.format == "json":
            print(json.dumps({"matched": len(filtered), "summary": summary}, indent=2))
        else:
            print(f"matched={len(filtered)}")
            for key, entry in sorted(summary.items()):
                label = key or "(all)"
                extras = " ".join(f"{k}={v}" for k, v in entry.items() if k != "count")
                print(f"{label}: count={entry['count']} {extras}".rstrip())
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
