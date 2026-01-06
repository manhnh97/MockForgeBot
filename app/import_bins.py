"""
One-off helper script to import/update BIN information from a CSV file.

Intended usage (from host):

1) Place your CSV somewhere under the project, e.g. `app/bin-list-data.csv`.
   Expected header columns (case-insensitive):
       - bin_prefix  (required)
       - type
       - network
       - bank
       - country
       - country_code

2) With docker-compose DB + api running, execute:

   docker compose exec -T api python app/import_bins.py /app/app/bin-list-data.csv

The script will:
 - Read each row
 - Normalize the BIN prefix to 6 digits
 - Call store_bin_info() for each BIN
"""

import argparse
import csv
import sys
from typing import Dict

from db import store_bin_info


REQUIRED_COLUMN = "bin_prefix"
OPTIONAL_COLUMNS = [
    "type",
    "network",
    "bank",
    "country",
    "country_code",
    # Optional explicit last-updated timestamp, e.g. "2025-12-31T23:59:59Z"
    # If missing or empty, the database will use NOW().
    "updated_at",
]


def _normalize_header(name: str) -> str:
    return (name or "").strip().lower()


def _resolve_column(headers: Dict[str, str], logical: str, candidates: list[str]) -> str | None:
    """
    Given normalized->original headers mapping, find the original header name
    matching any of the candidate normalized names.
    """
    for cand in candidates:
        key = _normalize_header(cand)
        if key in headers:
            return headers[key]
    return None


def import_bins(csv_path: str) -> int:
    """
    Import BINs from a CSV file.

    Returns number of successfully imported rows.
    """
    success_count = 0
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            print("ERROR: CSV has no header row", file=sys.stderr)
            return 0

        # Build a mapping from normalized header -> original header
        headers = { _normalize_header(h): h for h in reader.fieldnames }

        # Map logical columns to actual CSV headers (supporting common variants)
        bin_prefix_col = _resolve_column(headers, "bin_prefix", ["bin_prefix", "bin"])
        if bin_prefix_col is None:
            print(
                "ERROR: CSV must contain a BIN column (bin_prefix or BIN). "
                f"Found columns: {', '.join(reader.fieldnames)}",
                file=sys.stderr,
            )
            return 0

        column_map: Dict[str, str] = {}
        # Logical field -> possible CSV header names
        candidates_map = {
            "type": ["type"],
            "network": ["network", "brand"],
            "bank": ["bank", "issuer"],
            "country": ["country", "countryname"],
            "country_code": ["country_code", "isocode2", "iso2"],
            "updated_at": ["updated_at", "date_updated", "last_updated"],
        }
        for logical, candidates in candidates_map.items():
            col = _resolve_column(headers, logical, candidates)
            if col is not None:
                column_map[logical] = col

        for idx, row in enumerate(reader, start=2):  # start=2 to account for header line
            raw_bin = row.get(bin_prefix_col, "") or ""
            bin_prefix = "".join(ch for ch in raw_bin if ch.isdigit())[:6]
            if len(bin_prefix) != 6:
                print(f"SKIP line {idx}: invalid bin_prefix '{raw_bin}'", file=sys.stderr)
                continue

            info: Dict[str, str] = {}
            for logical in OPTIONAL_COLUMNS:
                original = column_map.get(logical)
                if original is not None:
                    info[logical] = (row.get(original) or "").strip()

            ok = store_bin_info(bin_prefix, info)
            if not ok:
                print(f"ERROR line {idx}: failed to store BIN {bin_prefix}", file=sys.stderr)
                continue

            success_count += 1

    print(f"Imported/updated {success_count} BIN rows from {csv_path}")
    return success_count


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Import BIN information from CSV into PostgreSQL.")
    parser.add_argument(
        "csv_path",
        help="Path to CSV file (inside the container, e.g. /app/app/bin-list-data.csv)",
    )
    args = parser.parse_args(argv)

    try:
        import_bins(args.csv_path)
        return 0
    except FileNotFoundError:
        print(f"ERROR: File not found: {args.csv_path}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"ERROR: Unexpected error while importing: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())


