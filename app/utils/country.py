"""
Country-related helpers shared across commands.
"""
from __future__ import annotations

import pycountry

# Common country code aliases (non-standard but frequently used)
COUNTRY_CODE_ALIASES = {
    "UK": "GB",  # United Kingdom
    "EN": "GB",  # England -> GB
    "SU": "RU",  # Soviet Union -> Russia
}


def normalize_country_code(code: str) -> str:
    """
    Normalize country code, handling aliases.
    """
    code_upper = code.upper()
    return COUNTRY_CODE_ALIASES.get(code_upper, code_upper)


def is_valid_iso_code(code: str) -> bool:
    """
    Check if a string is a valid ISO 3166-1 alpha-2 country code.
    """
    return len(code) == 2 and code.isalpha()


def get_country_flag_emoji(country_code: str) -> str:
    """
    Get country flag emoji from ISO code.
    """
    try:
        flag_offset = 127397
        return "".join(chr(ord(char) + flag_offset) for char in country_code.upper())
    except Exception:
        return "🏳️"


def get_country_name(iso_code: str) -> str:
    """
    Resolve country name from ISO alpha-2 code. Falls back to the code if unknown.
    """
    try:
        country = pycountry.countries.get(alpha_2=iso_code.upper())
        return country.name if country else iso_code
    except Exception:
        return iso_code

