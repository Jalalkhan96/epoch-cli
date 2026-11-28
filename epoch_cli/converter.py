"""Conversion helpers between Unix timestamps and human-readable dates.

A Unix timestamp is the number of seconds (or milliseconds with
``milliseconds=True``) since 1970-01-01 00:00:00 UTC. All helpers here are
pure functions so they are easy to test and reuse.
"""

from __future__ import annotations

import re
from datetime import datetime, timezone

__all__ = [
    "is_timestamp",
    "timestamp_to_datetime",
    "datetime_to_timestamp",
    "parse_datetime",
    "format_datetime",
]

# An optional minus sign, digits, and an optional fractional part.
_TIMESTAMP_RE = re.compile(r"^-?\d+(\.\d+)?$")


def is_timestamp(value: str) -> bool:
    """Return True when *value* looks like a plain Unix timestamp."""
    return bool(_TIMESTAMP_RE.match(value.strip()))


def timestamp_to_datetime(value, *, milliseconds: bool = False,
                          utc: bool = True) -> datetime:
    """Convert a Unix timestamp to an aware ``datetime``.

    ``value`` may be an int, a float, or a numeric string. With
    ``milliseconds=True`` the value is treated as milliseconds since the
    epoch. ``utc=True`` returns the time in UTC; otherwise the time is
    returned in the local timezone.
    """
    seconds = float(value)
    if milliseconds:
        seconds /= 1000.0
    if utc:
        return datetime.fromtimestamp(seconds, tz=timezone.utc)
    return datetime.fromtimestamp(seconds).astimezone()


def datetime_to_timestamp(moment: datetime, *, milliseconds: bool = False,
                          utc: bool = True) -> float:
    """Convert a ``datetime`` to a Unix timestamp (seconds by default).

    A naive datetime is assumed to be in UTC when ``utc=True`` and in the
    local timezone otherwise. With ``milliseconds=True`` the result is in
    milliseconds instead of seconds.
    """
    if moment.tzinfo is None:
        if utc:
            moment = moment.replace(tzinfo=timezone.utc)
        else:
            moment = moment.astimezone()
    seconds = moment.timestamp()
    if milliseconds:
        return seconds * 1000.0
    return seconds


def parse_datetime(text: str, fmt: str | None = None) -> datetime:
    """Parse a date/time string into a ``datetime``.

    With ``fmt`` the string is parsed with ``strptime`` using that format.
    Without it, ISO 8601 strings are accepted (``fromisoformat``), including
    ``"2023-11-14"``, ``"2023-11-14 22:13:20"`` and values with a ``T``
    separator or a timezone offset. Raises ``ValueError`` on bad input.
    """
    text = text.strip()
    if not text:
        raise ValueError("empty date/time string")
    if fmt:
        return datetime.strptime(text, fmt)
    try:
        return datetime.fromisoformat(text)
    except ValueError:
        pass
    # fromisoformat on older spellings: allow a space-separated date/time
    # without seconds and a trailing "Z" for UTC.
    cleaned = text[:-1] + "+00:00" if text.endswith(("Z", "z")) else text
    try:
        return datetime.fromisoformat(cleaned)
    except ValueError:
        raise ValueError(f"cannot parse date/time: {text!r}")


def format_datetime(moment: datetime, fmt: str | None = None) -> str:
    """Format a ``datetime`` as text.

    With ``fmt`` the value is rendered with ``strftime``; without it the
    ISO 8601 form is used (``YYYY-MM-DD HH:MM:SS`` plus offset when aware).
    """
    if fmt:
        return moment.strftime(fmt)
    return moment.isoformat(sep=" ")
