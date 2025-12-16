"""
IBAN generation helper built on schwifty.
"""
from __future__ import annotations

from typing import Dict

from schwifty import IBAN

from utils.country import (
    get_country_flag_emoji,
    get_country_name,
    is_valid_iso_code,
    normalize_country_code,
)


class IBANGenerationError(Exception):
    """Raised when an IBAN cannot be generated for the requested country."""


def generate_iban(country_code: str) -> Dict[str, str]:
    """
    Generate a valid IBAN for the given country code.

    Returns a dict with iso, iban, country_name, flag.
    """
    iso_code = normalize_country_code(country_code)
    if not is_valid_iso_code(iso_code):
        raise ValueError(f"Invalid ISO code: {iso_code}")

    try:
        iban_obj = IBAN.random(country_code=iso_code)
    except Exception as exc:  # schwifty raises ValueError for unsupported
        raise IBANGenerationError(f"Unsupported country for IBAN: {iso_code}") from exc

    country_name = get_country_name(iso_code)
    return {
        "iso": iso_code,
        "iban": iban_obj.compact,
        "country_name": country_name,
        "flag": get_country_flag_emoji(iso_code),
    }

