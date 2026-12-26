# base.py
"""
Base/common utilities for data generation.
Contains functions shared across all country-specific generators.

Design goals (2026 refactor):
- Deterministic when a seed (or rng) is provided: same seed => same output.
- Backward-compatible: older call sites that don't pass rng will still work.
- Single canonical DOB generator: _generate_dob(rng, ...).
- Avoid global random in any path that is intended to be deterministic.
"""
import os
import re
import random
import string
import unicodedata
from datetime import datetime, timedelta, date
from typing import Dict, Any, Optional, Tuple, List

# pandas for pgeocode data handling
try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False
    pd = None

import pycountry

try:
    import phonenumbers
    from phonenumbers import NumberParseException, PhoneNumberFormat
except ImportError:
    phonenumbers = None
    NumberParseException = None
    PhoneNumberFormat = None

# Mimesis library for data generation
try:
    from mimesis import Person, Address
    from mimesis.locales import Locale
    from mimesis.enums import Gender as MimesisGender
    MIMESIS_AVAILABLE = True
except ImportError:
    MIMESIS_AVAILABLE = False
    Person = None
    Address = None
    Locale = None
    MimesisGender = None

# Legacy Faker support (deprecated, kept for backward compatibility)
try:
    from faker import Faker
    FAKER_AVAILABLE = True
except ImportError:
    FAKER_AVAILABLE = False
    Faker = None

# Address and postal code validation libraries
try:
    import pgeocode
    PGEOCODE_AVAILABLE = True
    _pgeocode_cache: Dict[str, Any] = {}
except ImportError:
    PGEOCODE_AVAILABLE = False
    pgeocode = None
    _pgeocode_cache = {}

from identity_tracker import tracker
from data.street_names import get_street_names
from data.postal_formats import get_postal_code
from data.phone_formats import get_phone_number
from data.local_names import LOCAL_NAMES as _LOCAL_NAMES
from data.local_places import LOCAL_PLACES as _LOCAL_PLACES

# =========================
# Determinism helpers
# =========================

# Global base year/date for deterministic DOB calculations in seeded runs
BASE_YEAR = 2024
BASE_DATE = date(2024, 1, 1)

def get_rng(seed: Optional[int] = None) -> random.Random:
    """
    Create an RNG isolated from global random.

    - If seed is not None: deterministic RNG.
    - If seed is None: non-deterministic RNG (still isolated from global state).
    """
    if seed is None:
        # system-random seeded Random() instance (still isolated)
        return random.Random()
    return random.Random(seed)

def get_deterministic_today(seed: Optional[int], anchor_year: int = BASE_YEAR) -> date:
    """
    Deterministic 'today' helper for seeded runs.
    - If seed is not None: returns anchor_year-01-01
    - If seed is None: returns real date.today()
    """
    if seed is not None:
        return date(anchor_year, 1, 1)
    return date.today()

def _pick_rng(rng: Optional[random.Random]) -> random.Random:
    """Internal helper: always return an RNG (never use global random)."""
    return rng if rng is not None else get_rng(None)

# =========================
# Country lookup table - deterministic, NO AI
# =========================

COUNTRY_LOOKUP: Dict[str, str] = {}
for country in pycountry.countries:
    if hasattr(country, "alpha_2"):
        COUNTRY_LOOKUP[country.alpha_2.upper()] = country.name

# Cache for supported countries (computed once)
_SUPPORTED_COUNTRIES_CACHE: Optional[List[str]] = None

def get_country_name(iso_code: str) -> str:
    """
    Get country name from ISO 3166-1 alpha-2 code.
    Supports all valid country codes.
    """
    iso_code = iso_code.upper()
    country_name = COUNTRY_LOOKUP.get(iso_code)
    assert country_name is not None, f"Invalid ISO 3166-1 alpha-2 code: {iso_code}"
    return country_name

def get_supported_countries() -> list[str]:
    """Get list of all supported ISO 3166-1 alpha-2 country codes (cached)."""
    global _SUPPORTED_COUNTRIES_CACHE
    if _SUPPORTED_COUNTRIES_CACHE is None:
        _SUPPORTED_COUNTRIES_CACHE = sorted(COUNTRY_LOOKUP.keys())
    return _SUPPORTED_COUNTRIES_CACHE.copy()

def is_valid_country_code(iso_code: str) -> bool:
    """Check if an ISO 3166-1 alpha-2 country code is valid."""
    return iso_code.upper() in COUNTRY_LOOKUP

# =========================
# DOB / Birthday (Canonical)
# =========================

def _generate_dob(
    rng: random.Random,
    min_age: int = 25,
    max_age: int = 65,
    reference_date: Optional[date] = None,
) -> str:
    """
    Canonical DOB generator (YYYY-MM-DD), deterministic via rng.

    - If reference_date is provided, it is used.
    - Otherwise, BASE_DATE is used so the same seed produces stable ages.
    - Uses day=1..28 to avoid month-end invalid dates.
    """
    ref = reference_date or BASE_DATE
    age = rng.randint(min_age, max_age)
    year = ref.year - age
    month = rng.randint(1, 12)
    day = rng.randint(1, 28)
    return f"{year:04d}-{month:02d}-{day:02d}"

# Backward-compatible wrappers (deprecated)
def generate_birthday() -> str:
    """
    Legacy non-deterministic birthday generator.
    Kept for backward compatibility. Prefer _generate_dob(rng, ...).
    """
    rng = get_rng(None)
    # legacy-ish: reference_date is real today
    return _generate_dob(rng, min_age=25, max_age=70, reference_date=date.today())

def generate_birthday_with_rng(
    rng: random.Random,
    min_age: int = 25,
    max_age: int = 65,
    reference_date: Optional[date] = None,
) -> str:
    """
    Backward-compatible deterministic birthday generator.
    Prefer calling _generate_dob directly.
    """
    return _generate_dob(rng, min_age=min_age, max_age=max_age, reference_date=reference_date)

def validate_birthday(
    birthday: str,
    min_age: int = 18,
    max_age: int = 100,
    today: Optional[date] = None,
) -> bool:
    """
    Validate a birthday string in ISO format (YYYY-MM-DD).
    Optional `today` parameter helps deterministic validation in seeded tests.
    """
    try:
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", birthday):
            return False

        birth_date = datetime.strptime(birthday, "%Y-%m-%d").date()
        _today = today or date.today()

        age = _today.year - birth_date.year - (
            (_today.month, _today.day) < (birth_date.month, birth_date.day)
        )

        if age < min_age or age > max_age:
            return False

        if birth_date > _today:
            return False

        # Note: since we constrain generation to day<=28, leap-day issues mostly irrelevant,
        # but keep correctness for validation.
        if birth_date.month == 2 and birth_date.day == 29:
            y = birth_date.year
            if not (y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)):
                return False

        return True
    except (ValueError, TypeError):
        return False

# =========================
# Phone Number Validation (phonenumbers)
# =========================

def validate_phone_number(phone: str, iso_code: Optional[str] = None) -> bool:
    """Validate phone number using phonenumbers library."""
    if phonenumbers is None:
        return False
    try:
        parsed = phonenumbers.parse(phone, iso_code.upper() if iso_code else None)
        return phonenumbers.is_valid_number(parsed)
    except (NumberParseException, Exception):
        return False

def format_phone_number(
    phone: str,
    iso_code: Optional[str] = None,
    format_type: Optional[Any] = None,
) -> Optional[str]:
    """Format phone number using phonenumbers library."""
    if phonenumbers is None or PhoneNumberFormat is None:
        return None
    try:
        if format_type is None:
            format_type = PhoneNumberFormat.INTERNATIONAL
        parsed = phonenumbers.parse(phone, iso_code.upper() if iso_code else None)
        return phonenumbers.format_number(parsed, format_type)
    except (NumberParseException, Exception):
        return None

def get_phone_country_code(phone: str) -> Optional[str]:
    """Get region code from phone number using phonenumbers library."""
    if phonenumbers is None:
        return None
    try:
        parsed = phonenumbers.parse(phone, None)
        region = phonenumbers.region_code_for_number(parsed)
        return region if region else None
    except (NumberParseException, Exception):
        return None

# =========================
# Gender Inference (now RNG-safe)
# =========================

def infer_gender_from_name(full_name: str, rng: Optional[random.Random] = None) -> str:
    """
    Infer gender from name using common patterns.
    Returns: 'male', 'female', or 'other' (fallback avoids global random).
    """
    _rng = _pick_rng(rng)

    if not full_name:
        return _rng.choice(["male", "female", "other"])

    name_lower = full_name.lower()
    name_parts = name_lower.split()

    female_first_names = [
        "emily","emma","sophie","sarah","marie","maria","maría","anna","ana",
        "sanne","giulia","sofía","fatima","sunita","lim","ling","mei",
        "hong","thu","lan","mai","ngoc","hoa","yen","linh","ha",
        "yuki","sakura","akiko","yumi","naomi","hana",
        "so-young","min-jung","ji-eun","hye-jin","seo-yeon","soo-jin","eun-ji",
        "xiaoli","fang","jing","li","yan","hui","wen",
    ]

    male_first_names = [
        "arun","arjun","johannes","erik","james","john","michael","david","robert",
        "william","richard","thomas","christopher","daniel","matthew",
        "anthony","mark","donald","paul","steven","andrew","joshua",
        "kenneth","kevin","brian","george","edward","ronald","timothy",
        "jason","jeffrey","ryan","jacob","gary","nicholas","eric",
        "stephen","jonathan","larry","justin","scott","brandon","benjamin",
        "samuel","frank","gregory","raymond","alexander","patrick","jack",
        "dennis","jerry","tyler","aaron","jose","henry","adam","douglas",
        "nathan","zachary","kyle","noah","ethan","jeremy","walter",
        "christian","keith","roger","terry","gerald","harold","sean",
        "austin","carl","arthur","lawrence","dylan","jesse","jordan",
        "bryan","billy","bruce","gabriel","logan","albert","alan",
        "juan","wayne","roy","ralph","eugene","louis","russell",
        "philip","akira","hiroshi","takeshi","kenji","yuki","ryo",
        "seung-jae","min-ho","ji-hoon","dong-hyun","sang-min","young-ho","sung-ho",
        "xiaoming","wei","jun","ming","feng","lei","gang","qiang",
        "sipho","thabo","kwame","kofi",
    ]

    korean_male_names = ["영호","민수","준호","성호","동현","민호","상훈","지훈","현우","준서",
                         "도현","시우","건우","우진","민준","서준","지호","준영","현준","윤호"]
    korean_female_names = ["지은","수진","미영","지영","은지","혜진","서연","민지","서현","지원",
                           "예진","지우","서윤","채원","지유","수아","하은","지안","소율","예은"]

    vietnamese_female_patterns = ["le thi","nguyen thi","tran thi","pham thi","hoang thi"]

    for pattern in vietnamese_female_patterns:
        if pattern in name_lower:
            return "female"

    has_korean = any("\uAC00" <= char <= "\uD7A3" for char in full_name)
    if has_korean:
        for male_name in korean_male_names:
            if male_name in full_name:
                return "male"
        for female_name in korean_female_names:
            if female_name in full_name:
                return "female"

    if name_parts:
        first_name = name_parts[0]
        for pattern in female_first_names:
            if pattern == first_name or first_name.startswith(pattern) or pattern in first_name:
                return "female"
        for pattern in male_first_names:
            if pattern == first_name or first_name.startswith(pattern) or pattern in first_name:
                return "male"

    for pattern in female_first_names:
        if pattern in name_lower:
            return "female"
    for pattern in male_first_names:
        if pattern in name_lower:
            return "male"

    return _rng.choice(["male", "female"])

def generate_gender(full_name: Optional[str] = None, rng: Optional[random.Random] = None) -> str:
    """Generate gender - infer from name if provided, otherwise RNG-safe random."""
    _rng = _pick_rng(rng)
    if full_name:
        return infer_gender_from_name(full_name, rng=_rng)
    return _rng.choice(["male", "female", "other"])

# =========================
# Email Generation (RNG-safe)
# =========================

def generate_random_string(length: int, rng: Optional[random.Random] = None) -> str:
    """Generate a random string of lowercase letters and numbers (RNG-safe)."""
    _rng = _pick_rng(rng)
    alphabet = string.ascii_lowercase + string.digits
    return "".join(_rng.choice(alphabet) for _ in range(length))

def remove_non_ascii(name: str) -> str:
    """Normalize name to remove non-ASCII characters."""
    normalized_name = unicodedata.normalize("NFKD", name)
    return "".join([c for c in normalized_name if ord(c) < 128])

_MAX_EMAIL_GENERATION_ATTEMPTS = 10
_MAX_PHONE_VALIDATION_ATTEMPTS = 10
_EMAIL_DOMAINS = ["gmail.com", "yahoo.com", "outlook.com", "hotmail.com"]

def generate_email_from_name(full_name: str, rng: Optional[random.Random] = None) -> str:
    """
    Generate email from name - freeze identity per request (no reuse).
    RNG-safe for deterministic runs.
    """
    _rng = _pick_rng(rng)

    full_name_ascii = remove_non_ascii(full_name)
    name_parts = full_name_ascii.lower().split()

    domain = tracker.get_unused_domain(_EMAIL_DOMAINS)

    if len(name_parts) >= 2:
        first = name_parts[0]
        last = name_parts[-1]
        username = f"{first}.{last}{generate_random_string(4, rng=_rng)}"
    else:
        username = f"{generate_random_string(6, rng=_rng)}"

    email = f"{username}@{domain}"

    attempt = 0
    while tracker.is_email_used(email) and attempt < _MAX_EMAIL_GENERATION_ATTEMPTS:
        username = f"{generate_random_string(6, rng=_rng)}"
        email = f"{username}@{domain}"
        attempt += 1

    tracker.add_email(email)
    tracker.add_name(full_name_ascii)
    return email

# =========================
# Credit Card Generation (RNG-safe)
# =========================

def calculate_luhn_check_digit(card_number_without_check: Optional[str]) -> str:
    """Calculate Luhn check digit for credit card number. Handles formatted input (spaces, hyphens)."""
    s = "".join(ch for ch in (card_number_without_check or "") if ch.isdigit())
    if not s:
        return ""
    digits = [int(d) for d in s]
    digits.reverse()

    total = 0
    for i, digit in enumerate(digits):
        if i % 2 == 0:
            doubled = digit * 2
            if doubled > 9:
                doubled -= 9
            total += doubled
        else:
            total += digit

    check_digit = (10 - (total % 10)) % 10
    return str(check_digit)

def luhn_is_valid(pan: Optional[str]) -> bool:
    """Return True if pan passes Luhn checksum. Handles common formatting (spaces, hyphens)."""
    if not pan:
        return False
    digits = "".join(ch for ch in pan if ch.isdigit())
    if not digits:
        return False

    total = 0
    reverse_digits = list(map(int, reversed(digits)))
    for i, d in enumerate(reverse_digits):
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0

def mask_pan(pan: Optional[str]) -> str:
    """Mask PAN for safe display. Shows only last 4 digits."""
    if not pan:
        return "****"
    digits = "".join(ch for ch in pan if ch.isdigit())
    if len(digits) < 4:
        return "****"
    return "**** **** **** " + digits[-4:]

CREDIT_CARD_LENGTH = 16
CARD_WITHOUT_CHECK_LENGTH = 15

def generate_credit_card_number(
    bin_pattern: str,
    count: int = 10,
    rng: Optional[random.Random] = None,
) -> list[str]:
    """
    Generate Luhn-valid test card numbers from a BIN/pattern (RNG-safe).

    Rules:
    - bin_pattern may contain digits and 'x'/'X' placeholders.
    - Output length is always 16 digits.
    - Luhn check digit is computed on the first 15 digits.
    """
    _rng = _pick_rng(rng)
    cards: list[str] = []
    pattern = (bin_pattern or "")[:CREDIT_CARD_LENGTH]

    for _ in range(count):
        body_chars: list[str] = []

        for ch in pattern:
            if ch in ("x", "X"):
                body_chars.append(str(_rng.randint(0, 9)))
            elif ch.isdigit():
                body_chars.append(ch)
            else:
                continue

            if len(body_chars) == CARD_WITHOUT_CHECK_LENGTH:
                break

        while len(body_chars) < CARD_WITHOUT_CHECK_LENGTH:
            body_chars.append(str(_rng.randint(0, 9)))

        card_without_check = "".join(body_chars)
        check_digit = calculate_luhn_check_digit(card_without_check)
        cards.append(card_without_check + check_digit)

    return cards

def generate_expiry_date(rng: Optional[random.Random] = None, years_ahead: int = 5, reference_date: Optional[date] = None) -> Tuple[str, str]:
    """Generate random expiry date (MM, YYYY) RNG-safe."""
    _rng = _pick_rng(rng)
    ref = reference_date or date.today()
    month = _rng.randint(1, 12)
    year = _rng.randint(ref.year, ref.year + years_ahead)
    return (f"{month:02d}", str(year))

def generate_cvv(rng: Optional[random.Random] = None) -> str:
    """Generate random CVV (3 digits) RNG-safe."""
    _rng = _pick_rng(rng)
    return f"{_rng.randint(100, 999)}"

DEFAULT_UNKNOWN = {
    "type": "CREDIT",
    "network": "UNKNOWN",
    "level": "STANDARD",
    "bank": "Unknown Bank",
    "country": "Unknown",
    "country_code": "XX",
}

def get_bin_info(bin_prefix: str) -> Dict[str, str]:
    """
    Get BIN information (sample/internal mapping).
    Always returns a copy to prevent mutation of internal database.
    """
    digits = "".join(c for c in (bin_prefix or "") if c.isdigit())
    if not digits:
        return DEFAULT_UNKNOWN.copy()

    bin_database = {
        "625814": {
            "type": "CREDIT",
            "network": "CHINA UNION PAY",
            "level": "BUSINESS",
            "bank": "SAMSUNG CARD CO., LTD.",
            "country": "Korea, Republic of",
            "country_code": "KR",
        },
        "457173": {
            "type": "DEBIT",
            "network": "VISA",
            "level": "VISA/DANKORT",
            "bank": "VESTJYSK BANK A/S",
            "country": "Denmark",
            "country_code": "DK",
        },
    }

    best_key = ""
    best_info = None
    for bin_key, info in bin_database.items():
        if bin_key.startswith(digits) or digits.startswith(bin_key):
            if len(bin_key) > len(best_key):
                best_key = bin_key
                best_info = info

    return dict(best_info) if best_info else DEFAULT_UNKNOWN.copy()

_bin_info_cache: Dict[str, Dict[str, str]] = {}
BIN_LENGTH = 6

def get_bin_info_cached(bin_input: str) -> Dict[str, str]:
    """
    Get BIN info with caching and normalization.
    Always returns a copy to prevent mutation.
    """
    digits = "".join(c for c in (bin_input or "") if c.isdigit())
    if len(digits) < BIN_LENGTH:
        return dict(get_bin_info(digits))

    bin_prefix = digits[:BIN_LENGTH]
    cached = _bin_info_cache.get(bin_prefix)
    if cached is not None:
        return dict(cached)

    info = dict(get_bin_info(bin_prefix))
    _bin_info_cache[bin_prefix] = info
    return dict(info)

# =========================
# Mimesis/Faker generation (mostly not deterministic)
# NOTE: libraries have their own randomness; we keep API but determinism is best-effort.
# =========================

_VN_TITLES = ["bác", "chú", "anh", "chị", "cô", "dì", "ông", "bà", "em", "cháu", "thầy", "cô giáo"]

_person_cache: Dict[Any, Any] = {}
_faker_cache: Dict[str, Any] = {}
_address_cache: Dict[Any, Any] = {}

def _filter_vietnamese_titles(name: str, iso_code: str) -> str:
    """Filter out Vietnamese honorific titles from generated names."""
    if iso_code.upper() != "VN":
        return name
    name_parts = name.split()
    filtered_parts = [part for part in name_parts if part.lower() not in _VN_TITLES]
    return " ".join(filtered_parts) if filtered_parts else name

def _get_cached_person(locale) -> Optional[Person]:
    if not MIMESIS_AVAILABLE or Person is None:
        return None
    obj = _person_cache.get(locale)
    if obj is not None:
        return obj
    try:
        obj = Person(locale)
        _person_cache.setdefault(locale, obj)
        return _person_cache[locale]
    except Exception:
        return None

def _get_cached_faker(locale: str) -> Optional[Faker]:
    if not FAKER_AVAILABLE or Faker is None:
        return None
    obj = _faker_cache.get(locale)
    if obj is not None:
        return obj
    try:
        obj = Faker(locale)
        _faker_cache.setdefault(locale, obj)
        return _faker_cache[locale]
    except Exception:
        return None

def _get_cached_address(locale) -> Optional[Address]:
    if not MIMESIS_AVAILABLE or Address is None:
        return None
    obj = _address_cache.get(locale)
    if obj is not None:
        return obj
    try:
        obj = Address(locale)
        _address_cache.setdefault(locale, obj)
        return _address_cache[locale]
    except Exception:
        return None

_MIMESIS_LOCALE_MAP = None


def _mimesis_locale_map():
    """Countries that have a real Mimesis locale (not the English default)."""
    global _MIMESIS_LOCALE_MAP
    if _MIMESIS_LOCALE_MAP is None:
        _MIMESIS_LOCALE_MAP = {}
    return _MIMESIS_LOCALE_MAP


def _get_mimesis_locale(iso_code: str):
    if not MIMESIS_AVAILABLE or Locale is None:
        return None

    iso_code = iso_code.upper()
    locale_mapping = {
        # English-speaking countries
        "US": Locale.EN, "GB": Locale.EN, "AU": Locale.EN, "NZ": Locale.EN, "IE": Locale.EN,
        "CA": Locale.EN, "IN": Locale.EN, "PH": Locale.EN, "SG": Locale.EN, "ZA": Locale.EN,
        "NG": Locale.EN, "KE": Locale.EN, "UG": Locale.EN, "SS": Locale.EN,
        "ZM": Locale.EN, "ZW": Locale.EN, "BW": Locale.EN, "NA": Locale.EN,
        "SZ": Locale.EN, "LS": Locale.EN, "MW": Locale.EN, "MU": Locale.EN,
        "SC": Locale.EN, "SL": Locale.EN, "LR": Locale.EN, "GH": Locale.EN,
        "GM": Locale.EN, "GY": Locale.EN, "FK": Locale.EN, "GS": Locale.EN,
        "FJ": Locale.EN, "PG": Locale.EN, "SB": Locale.EN, "VU": Locale.EN,
        "WS": Locale.EN, "TO": Locale.EN, "TV": Locale.EN, "KI": Locale.EN,
        "NR": Locale.EN, "PW": Locale.EN, "FM": Locale.EN, "MH": Locale.EN,
        "AS": Locale.EN, "GU": Locale.EN, "MP": Locale.EN, "VI": Locale.EN,
        "JM": Locale.EN, "BB": Locale.EN, "AG": Locale.EN, "DM": Locale.EN,
        "GD": Locale.EN, "LC": Locale.EN, "VC": Locale.EN, "KN": Locale.EN,
        "BS": Locale.EN, "BZ": Locale.EN, "KY": Locale.EN, "BM": Locale.EN,
        "TC": Locale.EN, "VG": Locale.EN, "AI": Locale.EN, "MS": Locale.EN,
        "SH": Locale.EN, "IO": Locale.EN, "CX": Locale.EN, "CC": Locale.EN, "NF": Locale.EN,
        "AQ": Locale.EN, "HM": Locale.EN, "PN": Locale.EN, "GI": Locale.EN,
        "JE": Locale.EN, "GG": Locale.EN, "IM": Locale.EN, "MT": Locale.EN,

        # German-speaking
        "DE": Locale.DE, "AT": Locale.DE, "CH": Locale.DE, "LI": Locale.DE,

        # French-speaking (partial)
        "FR": Locale.FR, "BE": Locale.FR, "LU": Locale.FR,

        # Italian-speaking
        "IT": Locale.IT, "SM": Locale.IT, "VA": Locale.IT,

        # Spanish-speaking
        "ES": Locale.ES, "MX": Locale.ES, "AR": Locale.ES, "CO": Locale.ES,
        "CL": Locale.ES, "PE": Locale.ES, "VE": Locale.ES, "UY": Locale.ES,
        "PY": Locale.ES, "BO": Locale.ES, "EC": Locale.ES, "PR": Locale.ES,
        "DO": Locale.ES, "GT": Locale.ES, "SV": Locale.ES, "HN": Locale.ES,
        "NI": Locale.ES, "CR": Locale.ES, "PA": Locale.ES, "CU": Locale.ES,

        # Portuguese-speaking
        "PT": Locale.PT, "BR": Locale.PT_BR, "AO": Locale.PT, "MZ": Locale.PT,
        "CV": Locale.PT, "GW": Locale.PT, "TL": Locale.PT,

        # Dutch-speaking
        "NL": Locale.NL, "SR": Locale.NL,

        # Other Europe
        "PL": Locale.PL, "RU": Locale.RU, "TR": Locale.TR, "SE": Locale.SV,
        "NO": Locale.NO, "DK": Locale.DA, "FI": Locale.FI, "GR": Locale.EL,
        "CZ": Locale.CS, "HU": Locale.HU, "HR": Locale.HR, "SK": Locale.SK,
        "SI": Locale.SL, "LT": Locale.LT, "LV": Locale.LV, "EE": Locale.ET,
        "IS": Locale.IS, "AD": Locale.CA,

        # Asia
        "JP": Locale.JA, "KR": Locale.KO, "CN": Locale.ZH, "TW": Locale.ZH,
        "HK": Locale.ZH, "MO": Locale.ZH, "VN": Locale.VI, "TH": Locale.TH,
        "ID": Locale.ID, "MY": Locale.MS, "BN": Locale.MS,

        # Middle East
        "IL": Locale.HE, "SA": Locale.AR, "AE": Locale.AR, "IQ": Locale.AR,
        "IR": Locale.FA, "YE": Locale.AR, "OM": Locale.AR, "QA": Locale.AR,
        "BH": Locale.AR, "KW": Locale.AR, "JO": Locale.AR, "LB": Locale.AR,
        "SY": Locale.AR, "PS": Locale.AR, "EG": Locale.AR,
    }

    global _MIMESIS_LOCALE_MAP
    _MIMESIS_LOCALE_MAP = locale_mapping
    try:
        return locale_mapping.get(iso_code)
    except Exception:
        return None

_BASE_FAKER_LOCALE_MAP = {
    "US": "en_US", "GB": "en_GB", "AU": "en_AU", "NZ": "en_NZ", "IE": "en_IE",
    "CA": "en_CA", "IN": "en_IN", "PH": "en_PH", "SG": "en_SG", "ZA": "en_ZA",
    "DE": "de_DE", "AT": "de_AT", "CH": "de_CH", "LI": "de_LI",
    "FR": "fr_FR", "BE": "fr_BE", "LU": "fr_LU",
    "IT": "it_IT",
    "ES": "es_ES", "MX": "es_MX",
    "PT": "pt_PT", "BR": "pt_BR",
    "NL": "nl_NL",
    "PL": "pl_PL", "RU": "ru_RU", "TR": "tr_TR", "SE": "sv_SE",
    "NO": "nb_NO", "DK": "da_DK", "FI": "fi_FI", "GR": "el_GR",
    "CZ": "cs_CZ", "HU": "hu_HU", "RO": "ro_RO", "BG": "bg_BG",
    "HR": "hr_HR", "SK": "sk_SK", "SI": "sl_SI", "LT": "lt_LT",
    "LV": "lv_LV", "EE": "et_EE", "IS": "is_IS",
    "AD": "ca_AD",
    "JP": "ja_JP", "KR": "ko_KR", "CN": "zh_CN", "TW": "zh_TW",
    "HK": "zh_HK", "MO": "zh_MO", "VN": "vi_VN", "TH": "th_TH",
    "ID": "id_ID", "MY": "ms_MY", "BN": "ms_BN",
    "KH": "km_KH", "LA": "lo_LA",
    "IL": "he_IL", "SA": "ar_SA", "AE": "ar_AE", "IQ": "ar_IQ",
    "IR": "fa_IR", "YE": "ar_YE", "OM": "ar_OM", "QA": "ar_QA",
    "BH": "ar_BH", "KW": "ar_KW", "JO": "ar_JO", "LB": "ar_LB",
    "SY": "ar_SY", "PS": "ar_PS", "EG": "ar_EG",
}

def _build_comprehensive_country_mapping() -> Dict[str, str]:
    mapping = _BASE_FAKER_LOCALE_MAP.copy()
    for c in pycountry.countries:
        if hasattr(c, "alpha_2"):
            alpha_2 = c.alpha_2.upper()
            if alpha_2 not in mapping:
                mapping[alpha_2] = "en_US"
    return mapping

ISO_TO_FAKER_LOCALE = _build_comprehensive_country_mapping()

def get_faker_locale(iso_code: str) -> str:
    iso_code = iso_code.upper()
    if iso_code not in COUNTRY_LOOKUP:
        return "en_US"
    locale = ISO_TO_FAKER_LOCALE.get(iso_code) or "en_US"
    if "," in locale:
        locale = locale.split(",")[0].strip()
    return locale

def _generate_local_name(iso_code: str, gender: Optional[str] = None) -> Tuple[str, str]:
    """Name from a country list, or a neutral synthetic label when none exists."""
    iso = iso_code.upper()
    rng = get_rng(None)
    g = (gender or "").lower()
    if g not in ("male", "female"):
        g = rng.choice(["male", "female"])
    pool = _LOCAL_NAMES.get(iso)
    if pool:
        first = rng.choice(pool[g])
        last = rng.choice(pool["last"])
        return (f"{first} {last}", g)
    # No locale and no name list: say so, instead of "John Doe (XX)".
    try:
        country = get_country_name(iso)
    except Exception:
        country = iso
    return (f"Synthetic {country} Resident", g)


def generate_full_name(iso_code: str, gender: Optional[str] = None) -> Tuple[str, str]:
    """
    Generate a full name using Mimesis (or Faker fallback) based on country locale.
    NOTE: This is best-effort deterministic; 3rd-party libs may not be seedable here.
    """
    iso_code = iso_code.upper()
    # Only use a locale library when this country actually has one.
    # Defaulting everyone else to English produced "John Doe (KE)" style names.
    has_locale = iso_code in _BASE_FAKER_LOCALE_MAP or (
        MIMESIS_AVAILABLE and Locale is not None and iso_code in _mimesis_locale_map()
    )
    if has_locale and MIMESIS_AVAILABLE and Person is not None:
        try:
            locale = _get_mimesis_locale(iso_code)
            if locale is not None:
                person = _get_cached_person(locale)
                if person:
                    if gender and gender.lower() in ["male", "female"] and MimesisGender is not None:
                        try:
                            if gender.lower() == "male":
                                first_name = person.first_name(gender=MimesisGender.MALE)
                                last_name = person.last_name()
                                name = _filter_vietnamese_titles(f"{first_name} {last_name}", iso_code)
                                return (name, "male")
                            else:
                                first_name = person.first_name(gender=MimesisGender.FEMALE)
                                last_name = person.last_name()
                                name = _filter_vietnamese_titles(f"{first_name} {last_name}", iso_code)
                                return (name, "female")
                        except Exception:
                            pass

                    name = _filter_vietnamese_titles(person.full_name(), iso_code)
                    inferred = infer_gender_from_name(name)
                    return (name, inferred)
        except Exception:
            pass

    if has_locale and FAKER_AVAILABLE:
        try:
            locale = get_faker_locale(iso_code)
            fake = _get_cached_faker(locale)
            if fake:
                if gender and gender.lower() in ["male", "female"]:
                    try:
                        if gender.lower() == "male":
                            first_name = fake.first_name_male() if hasattr(fake, "first_name_male") else fake.first_name()
                            last_name = fake.last_name()
                            name = _filter_vietnamese_titles(f"{first_name} {last_name}", iso_code)
                            return (name, "male")
                        else:
                            first_name = fake.first_name_female() if hasattr(fake, "first_name_female") else fake.first_name()
                            last_name = fake.last_name()
                            name = _filter_vietnamese_titles(f"{first_name} {last_name}", iso_code)
                            return (name, "female")
                    except Exception:
                        pass

                name = _filter_vietnamese_titles(fake.name(), iso_code)
                inferred = infer_gender_from_name(name)
                return (name, inferred)
        except Exception:
            pass

    return _generate_local_name(iso_code, gender)

def generate_state_or_region(iso_code: str) -> str:
    """Generate a state or region using Mimesis (or Faker fallback)."""
    places = _LOCAL_PLACES.get(iso_code.upper())
    if places:
        return _pick_rng(None).choice(places["region"])
    if MIMESIS_AVAILABLE and Address is not None:
        try:
            locale = _get_mimesis_locale(iso_code)
            if locale is not None:
                address = _get_cached_address(locale)
                if address:
                    try:
                        return address.state()
                    except Exception:
                        try:
                            return address.region()
                        except Exception:
                            return address.city()
        except Exception:
            pass

    if FAKER_AVAILABLE:
        try:
            locale = get_faker_locale(iso_code)
            fake = _get_cached_faker(locale)
            if not fake:
                return f"Region ({iso_code})"
            if hasattr(fake, "state"):
                return fake.state()
            if hasattr(fake, "administrative_unit"):
                return fake.administrative_unit()
            if hasattr(fake, "province"):
                return fake.province()
            return fake.city()
        except Exception:
            pass

    return f"Region ({iso_code})"

def generate_city_with_state(iso_code: str, state_name: Optional[str] = None) -> Tuple[str, str]:
    """Generate a city name and (optionally) keep a provided state/region."""
    places = _LOCAL_PLACES.get(iso_code.upper())
    if places:
        city = _pick_rng(None).choice(places["city"])
        return (city, state_name or _pick_rng(None).choice(places["region"]))
    if MIMESIS_AVAILABLE and Address is not None:
        try:
            locale = _get_mimesis_locale(iso_code)
            if locale is not None:
                address = _get_cached_address(locale)
                if address:
                    city = address.city()
                    if state_name:
                        return (city, state_name)
                    return (city, generate_state_or_region(iso_code))
        except Exception:
            pass

    if FAKER_AVAILABLE:
        try:
            locale = get_faker_locale(iso_code)
            fake = _get_cached_faker(locale)
            if fake:
                city = fake.city()
                return (city, state_name or generate_state_or_region(iso_code))
        except Exception:
            pass

    return (f"City ({iso_code})", state_name or f"Region ({iso_code})")

def generate_city(iso_code: str) -> str:
    city, _ = generate_city_with_state(iso_code)
    return city

# =========================
# Street / Postal / Phone (RNG-safe wrappers)
# =========================

def generate_street_address(iso_code: str, rng: Optional[random.Random] = None) -> str:
    """Generate street address using country-specific templates (RNG-safe)."""
    _rng = _pick_rng(rng)
    iso_code = iso_code.upper()
    numbers = _rng.randint(1, 9999)

    streets = get_street_names(iso_code)
    street = _rng.choice(streets) if streets else "Main St"

    if iso_code == "JP":
        building = _rng.randint(1, 99)
        block = _rng.randint(1, 99)
        unit = _rng.randint(1, 99)
        return f"{building}-{block}-{unit} {street}"

    return f"{numbers} {street}"

def generate_postal_code(iso_code: str, rng: Optional[random.Random] = None) -> str:
    """Generate postal code using country-specific format templates."""
    # postal templates might already be deterministic; keep RNG-safe future option
    return get_postal_code(iso_code.upper())

def generate_phone(iso_code: str, format_output: bool = False) -> str:
    """Generate phone number using country-specific format templates (no faker)."""
    iso_code = iso_code.upper()
    phone = get_phone_number(iso_code)
    if format_output and phonenumbers is not None:
        formatted = format_phone_number(phone, iso_code)
        if formatted:
            return formatted
    return phone

def generate_phone_with_validation(iso_code: str) -> str:
    """Generate a phone number that phonenumbers accepts for this country."""
    iso = iso_code.upper()
    phone = generate_phone(iso, format_output=False)

    if phonenumbers is None or PhoneNumberFormat is None:
        return phone

    for _ in range(_MAX_PHONE_VALIDATION_ATTEMPTS):
        try:
            parsed = phonenumbers.parse(phone, iso)
            if (
                phonenumbers.is_valid_number(parsed)
                and phonenumbers.region_code_for_number(parsed) in (iso, None)
            ):
                formatted = phonenumbers.format_number(parsed, PhoneNumberFormat.E164)
                return formatted if formatted else phone
        except (NumberParseException, Exception):
            pass
        phone = generate_phone(iso, format_output=False)

    from data.phone_formats import generate_realistic_phone
    realistic = generate_realistic_phone(iso)
    return realistic if realistic else phone

def _get_pgeocode_instance(iso_code: str):
    """Get or create a pgeocode instance for a country (with caching)."""
    if not PGEOCODE_AVAILABLE or not pgeocode:
        return None

    iso_upper = iso_code.upper()
    if iso_upper not in _pgeocode_cache:
        try:
            _pgeocode_cache[iso_upper] = pgeocode.Nominatim(iso_upper)
        except Exception:
            _pgeocode_cache[iso_upper] = None

    return _pgeocode_cache.get(iso_upper)

def generate_postal_code_and_city(
    iso_code: str,
    state: Optional[str] = None,
    rng: Optional[random.Random] = None,
) -> Tuple[str, str]:
    """
    Generate postal code and city together.
    Uses pgeocode when possible; RNG-safe sampling.
    """
    _rng = _pick_rng(rng)
    places = _LOCAL_PLACES.get(iso_code.upper())
    if places:
        return (generate_postal_code(iso_code, rng=_rng), _rng.choice(places["city"]))
    nomi = _get_pgeocode_instance(iso_code)
    if nomi:
        try:
            # NOTE: pgeocode query APIs vary; we keep best-effort.
            # If `state` is provided, we attempt query_postal_code(state) but may fallback.
            if state:
                results = nomi.query_postal_code(state)
            else:
                results = None

            if results is not None and hasattr(results, "empty") and not results.empty:
                sample_size = min(50, len(results))
                if PANDAS_AVAILABLE and pd is not None:
                    sample = results.sample(n=sample_size, random_state=_rng.randint(0, 2**31 - 1)) if len(results) > sample_size else results
                else:
                    indices = _rng.sample(range(len(results)), min(sample_size, len(results)))
                    sample = results.iloc[indices] if hasattr(results, "iloc") else results

                for _, row in sample.iterrows():
                    postal_code = str(row.get("postal_code", "")).strip()
                    city = None
                    for col in ["place_name", "city", "municipality", "county"]:
                        if col in row:
                            val = row[col]
                            if PANDAS_AVAILABLE and pd is not None:
                                if pd.notna(val):
                                    city_val = str(val).strip()
                                else:
                                    continue
                            else:
                                city_val = str(val).strip() if val else None
                            if city_val and len(city_val) > 1 and city_val.lower() != "nan":
                                city = city_val
                                break

                    if postal_code and city:
                        return (postal_code, city)
        except Exception:
            pass

    postal_code = generate_postal_code(iso_code, rng=_rng)
    city, _ = generate_city_with_state(iso_code, state)
    return (postal_code, city)

def generate_postal_code_with_validation(
    iso_code: str,
    city: Optional[str] = None,
    state: Optional[str] = None,
    rng: Optional[random.Random] = None,
) -> str:
    """Generate postal code with validation using pgeocode (best-effort)."""
    _rng = _pick_rng(rng)
    nomi = _get_pgeocode_instance(iso_code)
    if nomi:
        try:
            if city:
                results = nomi.query_postal_code(city)
                if results is not None and hasattr(results, "empty") and not results.empty:
                    valid_codes = results["postal_code"].dropna().unique()
                    if len(valid_codes) > 0:
                        return str(_rng.choice(list(valid_codes)))
        except Exception:
            pass

    return generate_postal_code(iso_code, rng=_rng)

# =========================
# Quick validation assertions
# =========================

if __name__ == "__main__":
    assert luhn_is_valid("4242 4242-4242 4242") is True
    assert mask_pan("4242 4242-4242 4242") == "**** **** **** 4242"

    assert calculate_luhn_check_digit("----") == ""
    assert luhn_is_valid("----") is False
    assert luhn_is_valid("") is False
    assert luhn_is_valid(None) is False
    assert mask_pan("") == "****"
    assert mask_pan(None) == "****"
