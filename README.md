# epoch-cli

Convert Unix timestamps to human-readable dates and back again — from the
command line, a file, or stdin. Zero dependencies, Python 3.9+.

## Install

```bash
pip install .
```

This installs the `epoch-cli` command.

## Usage

```bash
# Timestamp -> date (UTC by default)
epoch-cli 1700000000
# 2023-11-14 22:13:20+00:00

# Date -> timestamp (auto-detected: text that is not a number is a date)
epoch-cli "2023-11-14 22:13:20"
# 1700000000

# Force a direction
epoch-cli --to-date 1700000000
epoch-cli --to-timestamp "2023-11-14 22:13:20"

# Milliseconds
epoch-cli --ms 1700000000000
epoch-cli --to-timestamp --ms "2023-11-14 22:13:20"
# 1700000000000

# Local timezone instead of UTC
epoch-cli --local 1700000000

# Custom output format (strftime) / input format (strptime)
epoch-cli --format "%Y-%m-%d" 1700000000
# 2023-11-14
epoch-cli --to-timestamp --format "%d/%m/%Y %H:%M" "14/11/2023 22:13"
# 1700000000

# Current time
epoch-cli --now
epoch-cli --now --to-date

# Files and stdin (one value per line; blank lines are skipped)
epoch-cli --file timestamps.txt
echo "2023-11-14 22:13:20" | epoch-cli --to-timestamp

# Machine-readable output: one JSON object per line
epoch-cli --json 1700000000
# {"input": "1700000000", "output": "2023-11-14 22:13:20+00:00"}

# Write results to a file
epoch-cli --file timestamps.txt --output dates.txt
```

Bad inputs print a clear error to stderr and the run exits with status 1;
good lines are still converted. With no arguments and no piped input,
`epoch-cli` prints its usage and exits with status 2.

## Library use

```python
from epoch_cli import timestamp_to_datetime, datetime_to_timestamp, parse_datetime

timestamp_to_datetime(1700000000)          # datetime(2023, 11, 14, 22, 13, 20, tzinfo=utc)
datetime_to_timestamp(parse_datetime("2023-11-14 22:13:20"))  # 1700000000.0
```

## Tests

```bash
python -m pytest
```

## License

MIT — see [LICENSE](LICENSE).
