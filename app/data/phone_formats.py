"""
phone_formats.py

Country-specific phone number generators (mobile-first).
Designed for fake data generation with realistic, modern formats.
Safe for form testing & bot usage.

Author: MockForgeBot
"""

import random
from typing import Callable


# =========================
# Helper utilities
# =========================

def rand_digits(n: int) -> str:
    """
    Generate a string of n random digits.
    
    Args:
        n: Number of digits to generate
    
    Returns:
        String of n random digits (0-9)
    """
    return "".join(str(random.randint(0, 9)) for _ in range(n))


# =========================
# Phone generators (STRICT)
# =========================

def phone_vn() -> str:
    """
    Generate Vietnam mobile phone number.
    Format: +84 xxx xxx xxx
    """
    return f"+84 {rand_digits(3)} {rand_digits(3)} {rand_digits(3)}"


def phone_us_ca(code: str) -> str:
    """
    Generate NANP (North American Numbering Plan) phone number.
    Format: +{code} {area}-{exchange}-{subscriber}
    
    Args:
        code: Country calling code (e.g., "1" for US/CA)
    
    Note:
        Area & exchange cannot start with 0 or 1
    """
    area = random.randint(201, 999)
    exchange = random.randint(201, 999)
    subscriber = random.randint(1000, 9999)
    return f"+{code} {area}-{exchange}-{subscriber}"


def phone_gb() -> str:
    # UK mobile: +44 7xxx xxxxxx
    return f"+44 7{random.randint(100,999)} {rand_digits(6)}"


def phone_de() -> str:
    # Germany mobile: +49 15x / 16x / 17x
    prefix = random.choice(["15", "16", "17"])
    return f"+49 {prefix}{random.randint(0,9)} {rand_digits(7)}"


def phone_fr() -> str:
    # France mobile: +33 6 xx xx xx xx or +33 7 xx xx xx xx
    prefix = random.choice(["6", "7"])
    return f"+33 {prefix} {rand_digits(2)} {rand_digits(2)} {rand_digits(2)} {rand_digits(2)}"


def phone_jp() -> str:
    # Japan mobile: +81 70/80/90 xxxx xxxx
    prefix = random.choice(["70", "80", "90"])
    return f"+81 {prefix}-{rand_digits(4)}-{rand_digits(4)}"


def phone_kr() -> str:
    # South Korea mobile: +82 10 xxxx xxxx
    return f"+82 10-{rand_digits(4)}-{rand_digits(4)}"


def phone_ge() -> str:
    """
    Georgia mobile: +995 5xx xx xx xx
    """
    return f"+995 5{random.randint(0,9)} {rand_digits(2)} {rand_digits(2)} {rand_digits(2)}"

def phone_cn() -> str:
    # China mobile: +86 13x / 15x / 18x
    prefix = random.choice(["13", "15", "18"])
    return f"+86 {prefix}{random.randint(0,9)}{rand_digits(8)}"


def phone_sg() -> str:
    # Singapore mobile: +65 8xxx xxxx / 9xxx xxxx
    prefix = random.choice(["8", "9"])
    return f"+65 {prefix}{rand_digits(3)} {rand_digits(4)}"


def phone_th() -> str:
    # Thailand mobile: +66 8x / 9x xxxx xxxx
    prefix = random.choice(["8", "9"])
    return f"+66 {prefix}{random.randint(0,9)} {rand_digits(4)} {rand_digits(4)}"


def phone_in() -> str:
    # India mobile: +91 9xxxxxxxxx
    return f"+91 {random.choice(['9','8','7','6'])}{rand_digits(9)}"


def phone_br() -> str:
    # Brazil mobile: +55 xx 9xxxx xxxx
    area = random.randint(11, 99)
    return f"+55 {area} 9{rand_digits(4)} {rand_digits(4)}"


def phone_mx() -> str:
    # Mexico mobile: +52 xxx xxx xxxx
    return f"+52 {rand_digits(3)} {rand_digits(3)} {rand_digits(4)}"


def phone_ae() -> str:
    # UAE mobile: +971 5x xxx xxxx
    return f"+971 5{random.randint(0,9)} {rand_digits(3)} {rand_digits(4)}"


def phone_mm() -> str:
    # Myanmar mobile: +95 9xxxxxxxxx
    return f"+95 9{rand_digits(8)}"


def phone_gr() -> str:
    # Greece mobile: +30 6xxxxxxxxx or +30 9xxxxxxxxx
    prefix = random.choice(["6", "9"])
    return f"+30 {prefix}{rand_digits(9)}"


# =========================
# Registry
# =========================

PHONE_GENERATORS: dict[str, Callable[[], str]] = {
    "VN": phone_vn,
    "US": lambda: phone_us_ca("1"),
    "CA": lambda: phone_us_ca("1"),
    "GB": phone_gb,
    "DE": phone_de,
    "FR": phone_fr,
    "JP": phone_jp,
    "KR": phone_kr,
    "GE": phone_ge,
    "CN": phone_cn,
    "SG": phone_sg,
    "TH": phone_th,
    "IN": phone_in,
    "BR": phone_br,
    "MX": phone_mx,
    "AE": phone_ae,
    # =========================
    # Additional popular countries
    # =========================
    "IT": lambda: phone_us_ca("39"),
    "ES": lambda: phone_us_ca("34"),
    "NL": lambda: phone_us_ca("31"),
    "SE": lambda: phone_us_ca("46"),
    "PL": lambda: phone_us_ca("48"),
    "DK": lambda: phone_us_ca("45"),
    "FI": lambda: phone_us_ca("358"),
    "NO": lambda: phone_us_ca("47"),
    "AT": lambda: phone_us_ca("43"),
    "CH": lambda: phone_us_ca("41"),
    "PT": lambda: phone_us_ca("351"),
    "BE": lambda: phone_us_ca("32"),
    "RO": lambda: phone_us_ca("40"),
    "HU": lambda: phone_us_ca("36"),
    "CZ": lambda: phone_us_ca("420"),
    "SA": lambda: phone_us_ca("966"),
    "QA": lambda: phone_us_ca("974"),
    "KW": lambda: phone_us_ca("965"),
    "OM": lambda: phone_us_ca("968"),
    "BH": lambda: phone_us_ca("973"),
    "IL": lambda: phone_us_ca("972"),
    "EG": lambda: phone_us_ca("20"),
    "NG": lambda: phone_us_ca("234"),
    "KE": lambda: phone_us_ca("254"),
    "MA": lambda: phone_us_ca("212"),
    "TN": lambda: phone_us_ca("216"),
    "ZA": lambda: phone_us_ca("27"),
    "GH": lambda: phone_us_ca("233"),
    "ET": lambda: phone_us_ca("251"),
    "PK": lambda: phone_us_ca("92"),
    "BD": lambda: phone_us_ca("880"),
    "LK": lambda: phone_us_ca("94"),
    "NP": lambda: phone_us_ca("977"),
    "UA": lambda: phone_us_ca("380"),
    "PH": lambda: phone_us_ca("63"),
    "MY": lambda: phone_us_ca("60"),
    "MM": phone_mm,
    "GR": phone_gr,
    "TW": lambda: phone_us_ca("886"),
}


# =========================
# Public API
# =========================

def get_phone_number(iso_code: str) -> str:
    """
    Generate a realistic mobile phone number for a country.
    
    Args:
        iso_code: ISO 3166-1 alpha-2 country code (e.g., "US", "VN", "DE")
    
    Returns:
        Formatted phone number string with country code
    
    Note:
        Falls back to generic format if country not supported
    """
    iso = iso_code.upper()
    generator = PHONE_GENERATORS.get(iso)

    if generator:
        return generator()

    # Generic fallback (safe, non-crashing)
    return f"+{rand_digits(2)} {rand_digits(3)} {rand_digits(3)} {rand_digits(4)}"
