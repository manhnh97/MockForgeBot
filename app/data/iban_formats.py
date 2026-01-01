"""
IBAN format specifications by country.

Format notation:
- n = numeric digit (0-9)
- a = uppercase letter (A-Z)
- c = alphanumeric character (A-Z, 0-9)
- !n = fixed number of numeric digits
- !a = fixed number of uppercase letters
- !c = fixed number of alphanumeric characters

Example: "AL2!n8!n16!c" means:
- 2 numeric digits
- 8 numeric digits
- 16 alphanumeric characters
"""
import re
from functools import lru_cache
from typing import Pattern, TypedDict


class IbanFormatSpec(TypedDict):
    """IBAN format specification for a country."""
    length: int
    format: str
    country: str


# IBAN format specifications
# Format: {country_code: {"length": total_length, "format": format_string, "country": country_name}}
IBAN_FORMATS: dict[str, IbanFormatSpec] = {
    "AL": {"length": 28, "format": "AL2!n8!n16!c", "country": "Albania"},
    "AD": {"length": 24, "format": "AD2!n4!n4!n12!c", "country": "Andorra"},
    "AT": {"length": 20, "format": "AT2!n5!n11!n", "country": "Austria"},
    "AZ": {"length": 28, "format": "AZ2!n4!a20!c", "country": "Azerbaijan, Republic of"},
    "BH": {"length": 22, "format": "BH2!n4!a14!c", "country": "Bahrain"},
    "BE": {"length": 16, "format": "BE2!n3!n7!n2!n", "country": "Belgium"},
    "BA": {"length": 20, "format": "BA2!n3!n3!n8!n2!n", "country": "Bosnia and Herzegovina"},
    "BR": {"length": 29, "format": "BR2!n8!n5!n10!n1!a1!c", "country": "Brazil"},
    "BG": {"length": 22, "format": "BG2!n4!a4!n2!n8!c", "country": "Bulgaria"},
    "CR": {"length": 21, "format": "CR2!n3!n14!n", "country": "Costa Rica"},
    "HR": {"length": 21, "format": "HR2!n7!n10!n", "country": "Croatia"},
    "CY": {"length": 28, "format": "CY2!n3!n5!n16!c", "country": "Cyprus"},
    "CZ": {"length": 24, "format": "CZ2!n4!n6!n10!n", "country": "Czech Republic"},
    "DK": {"length": 18, "format": "DK2!n4!n9!n1!n", "country": "Denmark"},
    "DO": {"length": 28, "format": "DO2!n4!c20!n", "country": "Dominican Republic"},
    "EE": {"length": 20, "format": "EE2!n2!n2!n11!n1!n", "country": "Estonia"},
    "FO": {"length": 18, "format": "FO2!n4!n9!n1!n", "country": "Faroe Islands"},
    "FI": {"length": 18, "format": "FI2!n6!n7!n1!n", "country": "Finland"},
    "FR": {"length": 27, "format": "FR2!n5!n5!n11!c2!n", "country": "France"},
    "GE": {"length": 22, "format": "GE2!n2!a16!n", "country": "Georgia"},
    "DE": {"length": 22, "format": "DE2!n8!n10!n", "country": "Germany"},
    "GI": {"length": 23, "format": "GI2!n4!a15!c", "country": "Gibraltar"},
    "GR": {"length": 27, "format": "GR2!n3!n4!n16!c", "country": "Greece"},
    "GL": {"length": 18, "format": "GL2!n4!n9!n1!n", "country": "Greenland"},
    "GT": {"length": 28, "format": "GT2!n4!c20!c", "country": "Guatemala"},
    "HU": {"length": 28, "format": "HU2!n3!n4!n1!n15!n1!n", "country": "Hungary"},
    "IS": {"length": 26, "format": "IS2!n4!n2!n6!n10!n", "country": "Iceland"},
    "IE": {"length": 22, "format": "IE2!n4!a6!n8!n", "country": "Ireland"},
    "IL": {"length": 23, "format": "IL2!n3!n3!n13!n", "country": "Israel"},
    "IT": {"length": 27, "format": "IT2!n1!a5!n5!n12!c", "country": "Italy"},
    "JO": {"length": 30, "format": "JO2!n4!a4!n18!c", "country": "Jordan"},
    "KZ": {"length": 20, "format": "KZ2!n3!n13!c", "country": "Kazakhstan"},
    "KW": {"length": 30, "format": "KW2!n4!a22!c", "country": "Kuwait"},
    "LV": {"length": 21, "format": "LV2!n4!a13!c", "country": "Latvia"},
    "LB": {"length": 28, "format": "LB2!n4!n20!c", "country": "Lebanon"},
    "LI": {"length": 21, "format": "LI2!n5!n12!c", "country": "Liechtenstein (Principality of)"},
    "LT": {"length": 20, "format": "LT2!n5!n11!n", "country": "Lithuania"},
    "LU": {"length": 20, "format": "LU2!n3!n13!c", "country": "Luxembourg"},
    "MK": {"length": 19, "format": "MK2!n3!n10!c2!n", "country": "Macedonia"},
    "MT": {"length": 31, "format": "MT2!n4!a5!n18!c", "country": "Malta"},
    "MR": {"length": 27, "format": "MR2!n5!n5!n11!n2!n", "country": "Mauritania"},
    "MU": {"length": 30, "format": "MU2!n4!a2!n2!n12!n3!n3!a", "country": "Mauritius"},
    "MD": {"length": 24, "format": "MD2!n2!c18!c", "country": "Moldova"},
    "MC": {"length": 27, "format": "MC2!n5!n5!n11!c2!n", "country": "Monaco"},
    "ME": {"length": 22, "format": "ME2!n3!n13!n2!n", "country": "Montenegro"},
    "NL": {"length": 18, "format": "NL2!n4!a10!n", "country": "Netherlands"},
    "NO": {"length": 15, "format": "NO2!n4!n6!n1!n", "country": "Norway"},
    "PK": {"length": 24, "format": "PK2!n4!a16!c", "country": "Pakistan"},
    "PL": {"length": 28, "format": "PL2!n8!n16!n", "country": "Poland"},
    "PS": {"length": 29, "format": "PS2!n4!a21!c", "country": "Palestinian Territory, Occupied"},
    "PT": {"length": 25, "format": "PT2!n4!n4!n11!n2!n", "country": "Portugal"},
    "QA": {"length": 29, "format": "QA2!n4!a21!c", "country": "Qatar"},
    "XK": {"length": 20, "format": "XK2!n4!n10!n2!n", "country": "Republic of Kosovo"},
    "RO": {"length": 24, "format": "RO2!n4!a16!c", "country": "Romania"},
    "LC": {"length": 32, "format": "LC2!n4!a24!c", "country": "Saint Lucia"},
    "SM": {"length": 27, "format": "SM2!n1!a5!n5!n12!c", "country": "San Marino"},
    "ST": {"length": 25, "format": "ST2!n8!n11!n2!n", "country": "Sao Tome And Principe"},
    "SA": {"length": 24, "format": "SA2!n2!n18!c", "country": "Saudi Arabia"},
    "RS": {"length": 22, "format": "RS2!n3!n13!n2!n", "country": "Serbia"},
    "SC": {"length": 31, "format": "SC2!n4!a2!n2!n16!n3!a", "country": "Seychelles"},
    "SK": {"length": 24, "format": "SK2!n4!n6!n10!n", "country": "Slovak Republic"},
    "SI": {"length": 19, "format": "SI2!n5!n8!n2!n", "country": "Slovenia"},
    "ES": {"length": 24, "format": "ES2!n4!n4!n1!n1!n10!n", "country": "Spain"},
    "SE": {"length": 24, "format": "SE2!n3!n16!n1!n", "country": "Sweden"},
    "CH": {"length": 21, "format": "CH2!n5!n12!c", "country": "Switzerland"},
    "TL": {"length": 23, "format": "TL2!n3!n14!n2!n", "country": "Timor-Leste"},
    "TN": {"length": 24, "format": "TN2!n2!n3!n13!n2!n", "country": "Tunisia"},
    "TR": {"length": 26, "format": "TR2!n5!n1!c16!c", "country": "Turkey"},
    "UA": {"length": 29, "format": "UA2!n6!n19!c", "country": "Ukraine"},
    "AE": {"length": 23, "format": "AE2!n3!n16!n", "country": "United Arab Emirates"},
    "GB": {"length": 22, "format": "GB2!n4!a6!n8!n", "country": "United Kingdom"},
    "VG": {"length": 24, "format": "VG2!n4!a16!n", "country": "Virgin Islands, British"},
    "YY": {"length": 34, "format": "YY2!n4!a8!n18!c", "country": "TestCountry1"},
    "ZZ": {"length": 35, "format": "ZZ2!n4!a9!n18!c", "country": "TestCountry2"},
}


def get_iban_format(iso_code: str) -> IbanFormatSpec | None:
    """
    Get IBAN format specification for a country.
    
    Args:
        iso_code: ISO 3166-1 alpha-2 country code
    
    Returns:
        Dictionary with 'length', 'format', and 'country' keys, or None if not found
    """
    return IBAN_FORMATS.get(iso_code.upper())


def get_iban_length(iso_code: str) -> int:
    """
    Get total IBAN length for a country.
    
    Args:
        iso_code: ISO 3166-1 alpha-2 country code
    
    Returns:
        Total IBAN length (default: 22 if not found)
    """
    format_info = get_iban_format(iso_code)
    if format_info:
        return format_info["length"]
    return 22  # Default length


def get_iban_bban_length(iso_code: str) -> int:
    """
    Get BBAN length for a country (total length - 4 for country code and check digits).
    
    Args:
        iso_code: ISO 3166-1 alpha-2 country code
    
    Returns:
        BBAN length (default: 18 if not found)
    """
    total_length = get_iban_length(iso_code)
    return total_length - 4  # Subtract 2 for country code and 2 for check digits


# --- Validation functions ---

_FORMAT_TOKEN_RE = re.compile(r"(\d+)!([nac])")


def _clean_iban(iban: str) -> str:
    """Uppercase + remove spaces and common separators."""
    return re.sub(r"[\s\-]+", "", iban or "").upper()


def _charclass_for(t: str) -> str:
    # n = digits, a = uppercase letters, c = alphanumeric
    if t == "n":
        return r"\d"
    if t == "a":
        return r"[A-Z]"
    if t == "c":
        return r"[A-Z0-9]"
    raise ValueError(f"Unknown format type: {t!r}")


@lru_cache(maxsize=None)
def format_to_regex(fmt: str) -> Pattern[str]:
    """
    Convert a SWIFT-like IBAN format string (e.g. 'DE2!n8!n10!n')
    into a compiled regex that matches the entire IBAN.
    """
    if not fmt or len(fmt) < 2:
        raise ValueError("Invalid format string")

    country = fmt[:2]
    if not country.isalpha() or not country.isupper():
        raise ValueError(f"Format must start with 2-letter country code, got: {country!r}")

    rest = fmt[2:]
    pos = 0
    parts = [r"^", re.escape(country)]

    while pos < len(rest):
        m = _FORMAT_TOKEN_RE.match(rest, pos)
        if not m:
            raise ValueError(f"Invalid token in format {fmt!r} at position {pos}: {rest[pos:pos+10]!r}")
        count = int(m.group(1))
        t = m.group(2)
        parts.append(f"{_charclass_for(t)}" + "{" + str(count) + "}")
        pos = m.end()

    parts.append(r"$")
    return re.compile("".join(parts))


def _iban_to_numeric_string_for_mod97(iban: str) -> str:
    """
    ISO 13616: move first 4 chars to end, convert letters A=10..Z=35.
    """
    rearranged = iban[4:] + iban[:4]
    out = []
    for ch in rearranged:
        if ch.isdigit():
            out.append(ch)
        elif "A" <= ch <= "Z":
            out.append(str(ord(ch) - ord("A") + 10))
        else:
            # any non [A-Z0-9] should fail earlier, but keep this strict
            raise ValueError(f"Invalid character in IBAN: {ch!r}")
    return "".join(out)


def iban_checksum_valid(iban: str) -> bool:
    """
    Returns True if mod-97 checksum == 1.
    Uses iterative mod to avoid huge integers.
    """
    iban = _clean_iban(iban)
    if len(iban) < 5:
        return False

    try:
        num = _iban_to_numeric_string_for_mod97(iban)
    except ValueError:
        return False

    remainder = 0
    for ch in num:
        remainder = (remainder * 10 + (ord(ch) - ord("0"))) % 97
    return remainder == 1


def validate_iban_structure(iban: str) -> bool:
    """
    Validate IBAN structure only (country known + length + regex format).
    Does not check checksum. Useful for data entry UI where you want to
    accept structurally correct IBANs even if checksum fails.
    
    Args:
        iban: IBAN string to validate
    
    Returns:
        True if structure is valid, False otherwise
    """
    iban = _clean_iban(iban)
    if len(iban) < 4:
        return False

    cc = iban[:2]
    info = get_iban_format(cc)
    if not info:
        return False

    if len(iban) != info["length"]:
        return False

    # structural format check
    try:
        rx = format_to_regex(info["format"])
    except ValueError:
        return False

    return rx.match(iban) is not None


def validate_iban(iban: str) -> bool:
    """
    Full validation:
    - known country format (or fails)
    - exact length match
    - structural match using your format notation
    - checksum (mod-97)
    
    Args:
        iban: IBAN string to validate
    
    Returns:
        True if IBAN is fully valid, False otherwise
    """
    return validate_iban_structure(iban) and iban_checksum_valid(iban)


def validate_iban_detailed(iban: str) -> tuple[bool, str]:
    """
    Detailed validation with error reason.
    Useful for APIs and debugging.
    
    Args:
        iban: IBAN string to validate
    
    Returns:
        Tuple of (is_valid: bool, reason: str)
        If valid, reason is "valid".
        If invalid, reason describes the failure:
        - "too short" - IBAN is less than 4 characters
        - "unknown country" - country code not recognized
        - "wrong length" - length doesn't match country format
        - "format mismatch" - structure doesn't match country format
        - "bad checksum" - mod-97 checksum validation failed
    """
    iban = _clean_iban(iban)
    if len(iban) < 4:
        return False, "too short"

    cc = iban[:2]
    info = get_iban_format(cc)
    if not info:
        return False, "unknown country"

    expected = info["length"]
    actual = len(iban)
    if actual != expected:
        return False, f"wrong length (expected {expected}, got {actual})"

    # structural format check
    try:
        rx = format_to_regex(info["format"])
    except ValueError:
        return False, "format mismatch"

    if rx.match(iban) is None:
        return False, "format mismatch"

    # checksum check
    if not iban_checksum_valid(iban):
        return False, "bad checksum"

    return True, "valid"


def validate_format_specs(formats: dict[str, IbanFormatSpec]) -> dict[str, str]:
    """
    Optional: sanity-check that declared 'length' matches the sum of segments in 'format'.
    Returns a dict {country_code: error_message} for any mismatches.
    """
    errors: dict[str, str] = {}
    for cc, info in formats.items():
        fmt = info["format"]
        declared = info["length"]

        if not fmt.startswith(cc):
            errors[cc] = f"format {fmt!r} does not start with country code {cc!r}"
            continue

        # compute length: 2 letters + sum of token counts
        total = 2
        pos = 2
        while pos < len(fmt):
            m = _FORMAT_TOKEN_RE.match(fmt, pos)
            if not m:
                errors[cc] = f"invalid token near {fmt[pos:pos+10]!r}"
                break
            total += int(m.group(1))
            pos = m.end()

        if cc not in errors and total != declared:
            errors[cc] = f"declared length {declared} != computed length {total} from {fmt!r}"

    return errors
