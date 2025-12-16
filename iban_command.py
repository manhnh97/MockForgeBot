"""
Simple CLI helper for IBAN reference data.

Sources:
- iban_country.COUNTRIES
- iban_mapp4.* (ISO codes, lengths, letter map, bank/sort code datasets)
"""

import argparse
from typing import Any, Dict, List, Optional

from iban_country import COUNTRIES
from iban_mapp4 import (
    CHARACTER_COUNTRIES,
    COUNTRY_LENGTH,
    GENERATED_WITHOUT_LENGTH,
    ISO_ABBREVIATIONS,
)


def get_country_info(country: str) -> Optional[Dict[str, Any]]:
    """Return combined IBAN reference info for a given country name (case-sensitive)."""
    if country not in COUNTRIES:
        return None

    iso = ISO_ABBREVIATIONS.get(country)
    length = COUNTRY_LENGTH.get(country)
    chars = CHARACTER_COUNTRIES.get(country)
    generated_without = GENERATED_WITHOUT_LENGTH.get(country)
    return {
        "country": country,
        "iso": iso,
        "length": length,
        "character_count": chars,
        "generated_without_length": generated_without,
    }


def list_countries() -> List[Dict[str, Any]]:
    """Return a list of country metadata with ISO codes and lengths when known."""
    rows: List[Dict[str, Any]] = []
    for country in COUNTRIES:
        rows.append(
            {
                "country": country,
                "iso": ISO_ABBREVIATIONS.get(country),
                "length": COUNTRY_LENGTH.get(country),
                "character_count": CHARACTER_COUNTRIES.get(country),
            }
        )
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="IBAN reference helper")
    parser.add_argument(
        "-c",
        "--country",
        help="Country name exactly as in COUNTRIES list (e.g., 'Netherlands')",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List all countries with ISO and length when available",
    )
    args = parser.parse_args()

    if args.list:
        for row in list_countries():
            print(
                f"{row['country']:<20} ISO={row['iso'] or '-':<3} "
                f"len={row['length'] or '-':<3} chars={row['character_count'] or '-'}"
            )
        return

    if args.country:
        info = get_country_info(args.country)
        if not info:
            print(f"Unknown country: {args.country}")
            return
        for key, val in info.items():
            print(f"{key}: {val}")
        return

    parser.print_help()


if __name__ == "__main__":
    main()

