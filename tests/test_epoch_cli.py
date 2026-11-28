"""Tests for epoch-cli: timestamp <-> date conversion and the CLI."""

import io
import json
from datetime import datetime, timezone

import pytest

from epoch_cli.converter import (
    datetime_to_timestamp,
    format_datetime,
    is_timestamp,
    parse_datetime,
    timestamp_to_datetime,
)
from epoch_cli.cli import convert_line, main

UTC = timezone.utc


# ---------------------------------------------------------------- converter

def test_is_timestamp_accepts_plain_and_negative():
    assert is_timestamp("1700000000")
    assert is_timestamp("1700000000.5")
    assert is_timestamp("-1")
    assert is_timestamp("  1700000000  ")


def test_is_timestamp_rejects_dates_and_text():
    assert not is_timestamp("2023-11-14")
    assert not is_timestamp("2023-11-14 22:13:20")
    assert not is_timestamp("hello")
    assert not is_timestamp("")
    assert not is_timestamp("1e9")


def test_timestamp_to_datetime_utc():
    moment = timestamp_to_datetime(1700000000, utc=True)
    assert (moment.year, moment.month, moment.day) == (2023, 11, 14)
    assert (moment.hour, moment.minute, moment.second) == (22, 13, 20)
    assert moment.tzinfo is UTC


def test_timestamp_to_datetime_epoch_zero():
    moment = timestamp_to_datetime(0, utc=True)
    assert (moment.year, moment.month, moment.day) == (1970, 1, 1)
    assert (moment.hour, moment.minute, moment.second) == (0, 0, 0)


def test_timestamp_to_datetime_milliseconds():
    moment = timestamp_to_datetime(1700000000000, milliseconds=True, utc=True)
    assert (moment.hour, moment.minute, moment.second) == (22, 13, 20)


def test_timestamp_to_datetime_local_round_trips():
    moment = timestamp_to_datetime(1700000000, utc=False)
    assert datetime_to_timestamp(moment, utc=False) == pytest.approx(1700000000.0)


def test_datetime_to_timestamp_naive_assumed_utc():
    moment = datetime(2023, 11, 14, 22, 13, 20)
    assert datetime_to_timestamp(moment, utc=True) == 1700000000.0


def test_datetime_to_timestamp_milliseconds():
    moment = datetime(2023, 11, 14, 22, 13, 20, tzinfo=UTC)
    assert datetime_to_timestamp(moment, milliseconds=True) == 1700000000000.0


def test_parse_datetime_iso_forms():
    assert parse_datetime("2023-11-14 22:13:20") == datetime(2023, 11, 14, 22, 13, 20)
    assert parse_datetime("2023-11-14T22:13:20") == datetime(2023, 11, 14, 22, 13, 20)
    assert parse_datetime("2023-11-14") == datetime(2023, 11, 14)
    assert parse_datetime("2023-11-14T22:13:20Z") == datetime(
        2023, 11, 14, 22, 13, 20, tzinfo=UTC)


def test_parse_datetime_custom_format():
    assert parse_datetime("14/11/2023 22:13", "%d/%m/%Y %H:%M") == datetime(
        2023, 11, 14, 22, 13)


def test_parse_datetime_bad_input_raises():
    with pytest.raises(ValueError):
        parse_datetime("not a date")
    with pytest.raises(ValueError):
        parse_datetime("")


def test_format_datetime_default_and_custom():
    moment = datetime(2023, 11, 14, 22, 13, 20, tzinfo=UTC)
    assert format_datetime(moment) == "2023-11-14 22:13:20+00:00"
    assert format_datetime(moment, "%Y-%m-%d") == "2023-11-14"
    assert format_datetime(moment, "%d %b %Y") == "14 Nov 2023"


# ---------------------------------------------------------------- convert_line

def test_convert_line_timestamp_to_date():
    assert convert_line("1700000000", to_date=False, to_timestamp=False,
                        utc=True, milliseconds=False, fmt=None) == \
        "2023-11-14 22:13:20+00:00"


def test_convert_line_date_to_timestamp():
    assert convert_line("2023-11-14 22:13:20", to_date=False, to_timestamp=False,
                        utc=True, milliseconds=False, fmt=None) == "1700000000"


def test_convert_line_forced_direction_rejects_wrong_kind():
    with pytest.raises(ValueError):
        convert_line("2023-11-14", to_date=True, to_timestamp=False,
                     utc=True, milliseconds=False, fmt=None)
    with pytest.raises(ValueError):
        convert_line("1700000000", to_date=False, to_timestamp=True,
                     utc=True, milliseconds=False, fmt=None)


def test_convert_line_milliseconds_and_format():
    assert convert_line("1700000000000", to_date=True, to_timestamp=False,
                        utc=True, milliseconds=True, fmt="%Y-%m-%d") == "2023-11-14"


# ---------------------------------------------------------------- CLI (main)

def test_cli_timestamp_argument(capsys):
    assert main(["1700000000"]) == 0
    assert capsys.readouterr().out.strip() == "2023-11-14 22:13:20+00:00"


def test_cli_date_argument(capsys):
    assert main(["--to-timestamp", "2023-11-14 22:13:20"]) == 0
    assert capsys.readouterr().out.strip() == "1700000000"


def test_cli_ms_and_format(capsys):
    assert main(["--ms", "--format", "%Y-%m-%d", "1700000000000"]) == 0
    assert capsys.readouterr().out.strip() == "2023-11-14"


def test_cli_json_output(capsys):
    assert main(["--json", "1700000000"]) == 0
    row = json.loads(capsys.readouterr().out.strip())
    assert row == {"input": "1700000000", "output": "2023-11-14 22:13:20+00:00"}


def test_cli_stdin_lines(capsys, monkeypatch):
    monkeypatch.setattr("sys.stdin", io.StringIO("1700000000\n2023-11-14 22:13:20\n"))
    assert main([]) == 0
    assert capsys.readouterr().out.splitlines() == [
        "2023-11-14 22:13:20+00:00",
        "1700000000",
    ]


def test_cli_bad_input_reports_error_and_exits_1(capsys):
    assert main(["not-a-date"]) == 1
    captured = capsys.readouterr()
    assert "error" in captured.err
    assert captured.out == ""


def test_cli_now_prints_a_number(capsys):
    assert main(["--now"]) == 0
    assert capsys.readouterr().out.strip().isdigit()
