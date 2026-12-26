"""
Hong Kong (HK) data generator.

Goal:
- Deterministic (seedable)
- Schema/format-correct for HK (no postal codes -> "N/A" or "")
- CLEARLY synthetic (tagged), not suitable for real identity / verification
"""

from __future__ import annotations

import random
import re
from datetime import date
from typing import Any, Dict, Optional

from datetime import date as _date

from .base import get_country_name, _generate_dob, get_deterministic_today


HK_ADMIN = {
    "Hong Kong Island": {
        "districts": {
            "Central and Western": [
                "Queen's Road Central", "Des Voeux Road Central", "Connaught Road Central",
                "Pedder Street", "Ice House Street", "Wyndham Street",
            ],
            "Wan Chai": [
                "Hennessy Road", "Lockhart Road", "Johnston Road",
                "Causeway Road", "Gloucester Road",
            ],
            "Eastern": [
                "King's Road", "Shau Kei Wan Road", "Tai Koo Shing Road",
                "Quarry Bay Street", "Island Eastern Corridor",
            ],
            "Southern": [
                "Aberdeen Main Road", "Pok Fu Lam Road", "Repulse Bay Road",
            ],
        }
    },
    "Kowloon": {
        "districts": {
            "Yau Tsim Mong": [
                "Nathan Road", "Canton Road", "Shanghai Street",
                "Jordan Road", "Mong Kok Road",
            ],
            "Sham Shui Po": [
                "Cheung Sha Wan Road", "Castle Peak Road", "Apliu Street",
                "Yen Chow Street", "Nam Cheong Street",
            ],
            "Kowloon City": [
                "Prince Edward Road West", "To Kwa Wan Road", "Ma Tau Wai Road",
                "Argyle Street", "Waterloo Road",
            ],
            "Wong Tai Sin": [
                "Shatin Pass Road", "Lung Cheung Road", "Choi Hung Road",
            ],
            "Kwun Tong": [
                "Kwun Tong Road", "Ngau Tau Kok Road", "Lam Tin Road",
            ],
        }
    },
    "New Territories": {
        "districts": {
            "Sha Tin": [
                "Sha Tin Centre Street", "Tai Chung Kiu Road", "Lek Yuen Bridge",
                "Fo Tan Road", "Ma On Shan Road",
            ],
            "Tsuen Wan": [
                "Castle Peak Road (Tsuen Wan)", "Texaco Road", "Tsuen Wan Road",
                "Tai Ho Road", "Shing Mun Road",
            ],
            "Tuen Mun": [
                "Tuen Mun Heung Sze Wui Road", "Castle Peak Road (Tuen Mun)",
                "Tuen Mun Road", "Wu Chui Road",
            ],
            "Yuen Long": [
                "Yuen Long Main Road", "Castle Peak Road (Yuen Long)", "Long Ping Road",
            ],
            "North": [
                "Fanling Highway", "Luen Wo Road", "San Wan Road",
            ],
        }
    },
}

HK_PHONE_PREFIX_MOBILE = ("5", "6", "9")
HK_PHONE_PREFIX_FIXED = ("2", "3")
HK_PHONE_PREFIX_ALL = HK_PHONE_PREFIX_MOBILE + HK_PHONE_PREFIX_FIXED

_TAG_RE = re.compile(r"^[A-Z0-9_-]{3,32}$")

# Strict address template (so validator can be strict and always pass)
# Example: Flat 12, 18/F, Pacific Harbour Tower, 88 Nathan Road
_ADDR_RE = re.compile(
    r"^Flat\s(\d{1,3}),\s(\d{1,2})/F,\s([A-Za-z0-9' -]{3,40}),\s(\d{1,4})\s(.+)$"
)


def _digits(rng: random.Random, n: int) -> str:
    return "".join(str(rng.randint(0, 9)) for _ in range(n))


def _generate_hk_phone(rng: random.Random) -> str:
    # HK: +852 + 8 digits. Some 5/6/9 and 2/3 ranges are not allocated,
    # so keep drawing until phonenumbers accepts the number.
    try:
        import phonenumbers
    except Exception:
        phonenumbers = None

    for _ in range(24):
        if rng.random() < 0.85:
            first_digit = rng.choice(HK_PHONE_PREFIX_MOBILE)
        else:
            first_digit = rng.choice(HK_PHONE_PREFIX_FIXED)
        candidate = f"+852{first_digit}{_digits(rng, 7)}"
        if phonenumbers is None:
            return candidate
        try:
            parsed = phonenumbers.parse(candidate, "HK")
            if phonenumbers.is_valid_number(parsed):
                return candidate
        except Exception:
            continue
    return "+85251234567"


def _generate_hk_name(rng: random.Random, tag: str) -> str:
    # Clearly synthetic
    return f"{tag} HK USER {_digits(rng, 6)}"




def validate_hk_profile(profile: Dict[str, Any], tag: str) -> bool:
    """
    Auto-reject rules for HK profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Hong Kong standards:
    - Full Name: Latin letters + spaces + numbers (allows synthetic data with tag)
    - Region: Must be in HK_ADMIN (Hong Kong uses "Region" not "State")
    - District: Must belong to region (stored in city field)
    - Postal Code: Hong Kong has NO postal code - must be "", "N/A", or "NA"
    - Phone: +852 + 8 digits, mobile typically starts with 5, 6, or 9
    - Birthday: ISO format (YYYY-MM-DD), valid date, age 18-100
    - Street: HK format with Flat, Floor, Building, Street
    
    NOTE: This generator creates synthetic data (tagged prefix, synthetic phone patterns).
    For production use, consider adding validation to detect and reject synthetic patterns:
    - Names containing tag prefix, USER, numbers
    - Postal codes other than N/A, "", null
    """
    from datetime import datetime, date
    
    # Rule 1: Country ISO code
    if profile.get("country_iso_code") != "HK":
        return False
    
    # Rule 2: Tag marker (for synthetic data)
    full_name = str(profile.get("full_name", ""))
    if tag not in full_name:
        return False
    
    # Rule 3: Region exists - Hong Kong uses "Region" not "State"
    region = str(profile.get("state_or_region", "")).strip()
    if region not in HK_ADMIN:
        return False
    
    # Rule 4: District exists in region (district stored in city field)
    district = str(profile.get("city", "")).strip()
    if district not in HK_ADMIN[region]["districts"]:
        return False
    
    # Rule 5: Postal Code - Hong Kong has NO postal code
    # Valid values: "", "N/A", "NA", null
    postal_code = str(profile.get("postal_code", "")).strip()
    if postal_code and postal_code.upper() not in ("N/A", "NA"):
        return False
    
    # Rule 6: Phone - Must be +852 + 8 digits
    phone = str(profile.get("phone", "")).strip()
    if not phone.startswith("+852"):
        return False
    
    # Extract digits after +852
    phone_digits = phone[4:].replace(" ", "").replace("-", "")
    if len(phone_digits) != 8 or not phone_digits.isdigit():
        return False
    
    # Mobile typically starts with 5, 6, or 9; Fixed line starts with 2 or 3
    if phone_digits[0] not in HK_PHONE_PREFIX_ALL:
        return False
    
    # Rule 7: Gender
    gender = str(profile.get("gender", "")).lower().strip()
    if gender not in ("male", "female"):
        return False
    
    # Rule 8: Birthday - ISO format (YYYY-MM-DD), valid date, age 18-100
    birthday = str(profile.get("birthday", ""))
    try:
        # Check format: YYYY-MM-DD
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", birthday):
            return False
        
        birth_date = datetime.strptime(birthday, "%Y-%m-%d").date()
        today = date.today()
        age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
        
        # Age must be between 18 and 100
        if age < 18 or age > 100:
            return False
        
        # Check for invalid dates (e.g., Feb 29 in non-leap years)
        if birth_date.month == 2 and birth_date.day == 29:
            # Check if it's a leap year
            if not (birth_date.year % 4 == 0 and (birth_date.year % 100 != 0 or birth_date.year % 400 == 0)):
                return False
        
        # Date must not be in the future
        if birth_date > today:
            return False
    except (ValueError, TypeError):
        return False
    
    # Rule 9: Street Address - Must match HK format template
    # Format: "Flat X, Y/F, Building Name, Z Street Name"
    street_address = str(profile.get("street_address", "")).strip()
    m = _ADDR_RE.match(street_address)
    if not m:
        return False
    
    # Rule 10: Street name must belong to district
    street_name = m.group(5).strip()
    valid_streets = HK_ADMIN[region]["districts"][district]
    if street_name not in valid_streets:
        return False
    
    return True


def generate_hk_profile(*, seed: Optional[int] = None, tag: str = "SYNTHETIC") -> Dict[str, Any]:
    """
    Deterministic HK profile generator.
    Always validates with validate_hk_profile().
    
    Args:
        seed: Optional random seed for deterministic generation
        tag: Tag prefix for synthetic names (default: "SYNTHETIC")
    """
    if not _TAG_RE.fullmatch(tag):
        raise ValueError("tag must be 3-32 chars, A-Z 0-9 _ - only.")

    rng = random.Random(seed)
    today = get_deterministic_today(seed) if seed is not None else _date.today()

    region = rng.choice(list(HK_ADMIN.keys()))
    district = rng.choice(list(HK_ADMIN[region]["districts"].keys()))
    street_name = rng.choice(HK_ADMIN[region]["districts"][district])

    # deterministic synthetic building name
    building_type = rng.choice(["Centre", "Plaza", "Tower", "Building", "Court", "Mansion"])
    building_prefix = rng.choice(
        ["Harbour", "Pacific", "Central", "Golden", "Union", "Grand", "Royal", "Empire", "Crystal", "Ocean", "Sunset"]
    )
    building_name = f"{building_prefix} {building_type}"

    floor = rng.randint(1, 40)
    unit = rng.randint(1, 20)
    street_no = rng.randint(1, 999)

    street_address = f"Flat {unit}, {floor}/F, {building_name}, {street_no} {street_name}"

    profile = {
        "country_iso_code": "HK",
        "country_name": get_country_name("HK"),
        "full_name": _generate_hk_name(rng, tag),
        "city": district,          # district
        "state_or_region": region, # region
        "gender": rng.choice(["male", "female"]),
        "birthday": _generate_dob(rng, min_age=25, max_age=65, reference_date=today),
        "phone": _generate_hk_phone(rng),
        "street_address": street_address,
        "postal_code": "N/A",      # HK typically has no postal code
    }

    if not validate_hk_profile(profile, tag=tag):
        raise RuntimeError("Generated profile failed validation (bug).")

    return profile


# Compatibility export (HK has no postcode ranges)
HK_POSTCODE_RANGES: Dict[str, Any] = {}
