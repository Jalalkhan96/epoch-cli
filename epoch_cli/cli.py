"""Command-line interface for epoch-cli.

Usage examples::

    epoch-cli 1700000000
    epoch-cli --to-timestamp "2023-11-14 22:13:20"
    epoch-cli --ms 1700000000000
    epoch-cli --local 1700000000
    epoch-cli --format "%Y-%m-%d" 1700000000
    epoch-cli --to-date --format "%d %b %Y" < timestamps.txt
    epoch-cli --now
    epoch-cli --now --to-date
    echo "2023-11-14 22:13:20" | epoch-cli --to-timestamp
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone

from .converter import (
    datetime_to_timestamp,
    format_datetime,
    is_timestamp,
    parse_datetime,
    timestamp_to_datetime,
)

__all__ = ["main", "build_parser", "convert_line"]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="epoch-cli",
        description="Convert Unix timestamps to dates and dates to Unix timestamps.",
    )
    parser.add_argument(
        "inputs",
        nargs="*",
        help="timestamps or date/time strings (one per argument; "
             "reads stdin when omitted)",
    )
    direction = parser.add_mutually_exclusive_group()
    direction.add_argument(
        "--to-date",
        action="store_true",
        help="treat every input as a timestamp and print a date",
    )
    direction.add_argument(
        "--to-timestamp",
        action="store_true",
        help="treat every input as a date/time string and print a timestamp",
    )
    parser.add_argument(
        "--utc",
        action="store_true",
        default=True,
        help="use UTC (default)",
    )
    parser.add_argument(
        "--local",
        action="store_true",
        help="use the local timezone instead of UTC",
    )
    parser.add_argument(
        "--ms",
        action="store_true",
        help="timestamps are in milliseconds instead of seconds",
    )
    parser.add_argument(
        "--format",
        metavar="FMT",
        default=None,
        help="strftime format for date output (or strptime format for "
             "date input with --to-timestamp)",
    )
    parser.add_argument(
        "--file",
        metavar="FILE",
        default=None,
        help="read one value per line from FILE ('-' reads stdin)",
    )
    parser.add_argument(
        "--output",
        metavar="FILE",
        default=None,
        help="write results to FILE instead of stdout",
    )
    parser.add_argument(
        "--now",
        action="store_true",
        help="print the current time (timestamp, or a date with --to-date)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="print one JSON object per line: {\"input\": ..., \"output\": ...}",
    )
    return parser


def convert_line(value: str, *, to_date: bool, to_timestamp: bool,
                 utc: bool, milliseconds: bool, fmt: str | None) -> str:
    """Convert one input value and return its output as text."""
    value = value.strip()
    if not value:
        raise ValueError("empty input")
    if to_timestamp or (not to_date and not is_timestamp(value)):
        moment = parse_datetime(value, fmt)
        stamp = datetime_to_timestamp(moment, milliseconds=milliseconds, utc=utc)
        if float(stamp).is_integer():
            stamp = int(stamp)
        return str(stamp)
    if to_date or is_timestamp(value):
        moment = timestamp_to_datetime(value, milliseconds=milliseconds, utc=utc)
        return format_datetime(moment, fmt)
    raise ValueError(f"cannot convert: {value!r}")


def _read_values(args) -> list[str]:
    if args.file is not None:
        if args.file == "-":
            return sys.stdin.read().splitlines()
        with open(args.file, encoding="utf-8") as handle:
            return handle.read().splitlines()
    if args.inputs:
        return list(args.inputs)
    if sys.stdin.isatty():
        return []
    return sys.stdin.read().splitlines()


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    utc = not args.local

    out = sys.stdout
    if args.output:
        out = open(args.output, "w", encoding="utf-8")

    try:
        if args.now:
            now = datetime.now(timezone.utc) if utc else datetime.now().astimezone()
            if args.to_date:
                line = format_datetime(now, args.format)
            else:
                stamp = datetime_to_timestamp(now, milliseconds=args.ms, utc=utc)
                line = str(int(stamp))
            if args.json:
                print(json.dumps({"input": "now", "output": line}), file=out)
            else:
                print(line, file=out)
            return 0

        values = _read_values(args)
        if not values:
            parser.error("no input values: pass arguments, --file, or pipe stdin")
            return 2

        errors = 0
        for raw in values:
            value = raw.strip()
            if not value:
                continue
            try:
                result = convert_line(
                    value,
                    to_date=args.to_date,
                    to_timestamp=args.to_timestamp,
                    utc=utc,
                    milliseconds=args.ms,
                    fmt=args.format,
                )
            except ValueError as exc:
                print(f"epoch-cli: error: {exc}", file=sys.stderr)
                errors += 1
                continue
            if args.json:
                print(json.dumps({"input": value, "output": result}), file=out)
            else:
                print(result, file=out)
        return 1 if errors else 0
    finally:
        if args.output:
            out.close()


if __name__ == "__main__":
    raise SystemExit(main())
