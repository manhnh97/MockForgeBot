"""
Brunei Darussalam (BN) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing districts/mukims/kampongs)
- District -> postal code (4 digits, numeric only, mandatory and reliable)
- Kampong-based address validation
- Deterministic via seed (same seed => same output)

NOTE: Brunei is "ASEAN small but data quite clean" market:
- Phone rules are country-specific (+673, 7 digits after +673, mobile starts with 7 or 8)
- Address format is kampong-based (District -> Mukim -> Kampong -> Street/House number)
- Name supports Latin + Arabic (bin/binti common), 1–4 words
- Postal code is mandatory (4 digits, numeric only, can cross-check District ↔ ZIP)
- National ID (IC) exists but optional (XX1234567 format, 2 letters + 7 digits, not for signup)
"""
import random
from typing import Dict, Any, Optional
from datetime import date, datetime

from .base import get_country_name


# Brunei administrative hierarchy (District -> Mukim -> Kampong)
# Brunei postal codes: 4 digits, numeric only, mandatory and reliable
# Can cross-check District ↔ ZIP (ranges provided)
BN_ADMIN: Dict[str, Dict[str, Any]] = {
    "Brunei-Muara": {
        "postcode_ranges": [(1000, 1999), (1400, 1499), (1500, 1599)],
        "mukims": {
            "Bandar Seri Begawan": {
                "kampongs": [
                    "Kampong Kiulap", "Kampong Gadong", "Kampong Berakas", "Kampong Kiarong",
                    "Kampong Rimba", "Kampong Mentiri", "Kampong Lambak", "Kampong Sengkurong",
                ],
                "postcodes": [1410, 1420, 1430, 1440, 1450, 1460, 1470, 1480],
            },
            "Kuala Belait": {
                "kampongs": [
                    "Kampong Seria", "Kampong Lumut", "Kampong Sungai Liang",
                ],
                "postcodes": [1510, 1520, 1530],
            },
        },
    },
    "Belait": {
        "postcode_ranges": [(2000, 2999)],
        "mukims": {
            "Kuala Belait": {
                "kampongs": [
                    "Kampong Kuala Belait", "Kampong Seria", "Kampong Sungai Liang",
                ],
                "postcodes": [2100, 2110, 2120],
            },
            "Seria": {
                "kampongs": [
                    "Kampong Seria", "Kampong Lumut",
                ],
                "postcodes": [2200, 2210],
            },
        },
    },
    "Tutong": {
        "postcode_ranges": [(3000, 3999)],
        "mukims": {
            "Pekan Tutong": {
                "kampongs": [
                    "Kampong Tutong", "Kampong Telisai", "Kampong Ukong",
                ],
                "postcodes": [3100, 3110, 3120],
            },
        },
    },
    "Temburong": {
        "postcode_ranges": [(4000, 4999)],
        "mukims": {
            "Pekan Bangar": {
                "kampongs": [
                    "Kampong Bangar", "Kampong Labu", "Kampong Amo",
                ],
                "postcodes": [4100, 4110, 4120],
            },
        },
    },
}


# Latin + Arabic names dataset (1–4 words, bin/binti common)
BN_NAMES = {
    "male": [
        "Ahmad", "Mohammad", "Ali", "Hassan", "Hussain", "Omar", "Yusuf", "Ibrahim",
        "Hamid", "Karim", "Rashid", "Nasir", "Farid", "Sami", "Tariq", "Zahir",
        "Abdul", "Aziz", "Faisal", "Hakim", "Jamal", "Khalid", "Malik", "Nabil",
        "John", "Michael", "David", "James", "Robert", "William",
    ],
    "female": [
        "Fatima", "Ayesha", "Zainab", "Maryam", "Aisha", "Hafsa", "Khadija", "Sana",
        "Amina", "Zara", "Hania", "Mariam", "Aiza", "Hoorain", "Eshaal", "Zunaira",
        "Hareem", "Anaya", "Zoya", "Hira", "Noor", "Layla", "Sara", "Yasmin",
        "Mary", "Patricia", "Jennifer", "Linda", "Elizabeth", "Sarah",
    ],
    "last": [
        "bin Ahmad", "bin Mohammad", "bin Ali", "bin Hassan", "bin Hussain",
        "binti Ahmad", "binti Mohammad", "binti Ali", "binti Hassan",
        "Abdullah", "Rahman", "Ibrahim", "Hassan", "Hussain", "Ali",
        "Smith", "Johnson", "Williams", "Brown", "Jones", "Lee", "Tan", "Wong",
    ],
}


# Brunei mobile phone format: +6737XXXXXX or +6738XXXXXX (7 digits after +673)
# Domestic: 7XXXXXX or 8XXXXXX (7 digits starting with 7 or 8)
# International: +6737XXXXXX or +6738XXXXXX (7 digits after +673)
# Common mistakes:
# - +67307... (extra 0) - should be +6737... or +6738...
# - 00673... (not normalized) - should be +673...
# - Missing +673 prefix
# - Validate like Malaysia (+60) - WRONG


def _generate_bn_phone(rng: random.Random) -> str:
    """
    Generate Brunei phone number: +6737XXXXXX or +6738XXXXXX (7 digits after +673).
    Mobile starts with 7 or 8.
    """
    # Mobile prefix (first digit after +673, must be 7 or 8)
    mobile_prefix = rng.choice(["7", "8"])
    # Remaining 6 digits
    rest = "".join(str(rng.randint(0, 9)) for _ in range(6))
    return f"+673{mobile_prefix}{rest}"


def _generate_bn_name(rng: random.Random, gender: str) -> str:
    """
    Generate Brunei name - Latin + Arabic, 1–4 words, bin/binti common.
    """
    first = rng.choice(BN_NAMES["male"] if gender == "male" else BN_NAMES["female"])

    # 15% chance of single word name (first name only)
    if rng.random() < 0.15:
        return first

    # 40% chance of first + last (2 words) - includes bin/binti
    if rng.random() < 0.571:
        last = rng.choice(BN_NAMES["last"])
        return f"{first} {last}"

    # 35% chance of first + middle + last (3 words)
    if rng.random() < 0.875:
        middle = rng.choice(BN_NAMES["male"] if gender == "male" else BN_NAMES["female"])
        last = rng.choice(BN_NAMES["last"])
        return f"{first} {middle} {last}"

    # 10% chance of first + middle1 + middle2 + last (4 words)
    middle1 = rng.choice(BN_NAMES["male"] if gender == "male" else BN_NAMES["female"])
    middle2 = rng.choice(BN_NAMES["male"] if gender == "male" else BN_NAMES["female"])
    last = rng.choice(BN_NAMES["last"])
    return f"{first} {middle1} {middle2} {last}"


def _generate_bn_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _generate_bn_ic(rng: random.Random) -> str:
    """
    Generate Brunei Identity Card (IC) - XX1234567 format (2 letters + 7 digits).
    """
    # Two uppercase letters
    letters = "".join(rng.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ") for _ in range(2))
    # Seven digits
    digits = "".join(str(rng.randint(0, 9)) for _ in range(7))
    return f"{letters}{digits}"


def _validate_bn_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for BN profiles.
    Returns True if profile is valid, False if should be rejected.

    Validation rules based on Brunei standards:
    - Full Name: Latin + Arabic (bin/binti), 1–100 characters (1–4 words allowed)
    - District: Must be in BN_ADMIN
    - City (Mukim): Must belong to district
    - Postal Code: MANDATORY (4 digits, numeric only, can cross-check District ↔ ZIP)
    - Phone: +6737XXXXXX or +6738XXXXXX (7 digits after +673, starts with 7 or 8)
      Common mistakes: +67307... (extra 0), 00673... (not normalized), missing +673
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18
    - Street: Kampong-based address validation
    - National ID (IC): Optional field (XX1234567 format, 2 letters + 7 digits, not for signup)
    """
    import re
    from datetime import datetime, date

    # Rule 1: Full Name – Latin + Arabic, 1–100 chars, 1–4 words
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 1 or len(full_name) > 100:
        return False

    # Allow Latin letters + Arabic script (Unicode \u0600-\u06FF) + spaces + apostrophes + hyphens
    if not re.match(r"^[A-Za-z\u0600-\u06FF\s'-]{1,100}$", full_name):
        return False

    # Must have 1-4 words
    words = full_name.split()
    if len(words) < 1 or len(words) > 4:
        return False

    # Rule 2: District exists
    district = str(profile.get("state_or_region", "")).strip()
    if district not in BN_ADMIN:
        return False

    # Rule 3: City (Mukim) exists in district
    city = str(profile.get("city", "")).strip()
    district_data = BN_ADMIN[district]
    if city not in district_data["mukims"]:
        return False

    # Rule 4: Postal Code – MANDATORY (4 digits, numeric only)
    postal_code = str(profile.get("postal_code", "")).strip()
    if not postal_code or len(postal_code) != 4 or not postal_code.isdigit():
        return False

    # Cross-check postal code against district postcode ranges
    postal_code_int = int(postal_code)
    pc_ok = False
    for lo, hi in district_data["postcode_ranges"]:
        if lo <= postal_code_int <= hi:
            pc_ok = True
            break
    if not pc_ok:
        return False

    # Rule 5: Street – Kampong-based address validation
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 3:
        return False

    # Allow Latin letters, numbers, spaces, commas, etc.
    if not re.match(r"^[A-Za-z0-9\s/.,-]{3,200}$", street_address):
        return False

    # Rule 6: Phone – Must be +6737XXXXXX or +6738XXXXXX (7 digits after +673)
    # CRITICAL: NO leading 0 after +673 (common mistake: +67307... should be +6737...)
    phone = str(profile.get("phone", "")).strip()

    # Normalize: Remove 00673 prefix if present (convert to +673)
    if phone.startswith("00673"):
        phone = "+673" + phone[5:]

    if not phone.startswith("+673"):
        return False

    # Extract digits after +673
    phone_digits = phone[4:].replace(" ", "").replace("-", "")

    # Must be 7 digits total after +673
    if len(phone_digits) != 7 or not phone_digits.isdigit():
        return False

    # First digit after +673 must be 7 or 8 (mobile prefix)
    # CRITICAL: Must NOT start with 0 (common mistake: +67307...)
    if phone_digits[0] not in ["7", "8"]:
        return False

    # Rule 7: Birthday – ISO format (YYYY-MM-DD), valid date, age ≥18
    birthday = str(profile.get("birthday", ""))
    try:
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", birthday):
            return False

        birth_date = datetime.strptime(birthday, "%Y-%m-%d").date()
        today = date.today()
        age = today.year - birth_date.year - (
            (today.month, today.day) < (birth_date.month, birth_date.day)
        )

        if age < 18 or age > 100:
            return False

        if birth_date.month == 2 and birth_date.day == 29:
            if not (birth_date.year % 4 == 0 and (birth_date.year % 100 != 0 or birth_date.year % 400 == 0)):
                return False

        if birth_date > today:
            return False
    except (ValueError, TypeError):
        return False

    # Rule 8: National ID (IC) – Optional field (XX1234567 format, 2 letters + 7 digits)
    national_id = profile.get("national_id", "")
    national_id = national_id.strip() if isinstance(national_id, str) else ""

    if national_id:
        if not re.match(r"^[A-Z]{2}\d{7}$", national_id):
            return False

    return True


def generate_bn_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    district = rng.choice(list(BN_ADMIN.keys()))
    district_data = BN_ADMIN[district]

    mukim = rng.choice(list(district_data["mukims"].keys()))
    mukim_data = district_data["mukims"][mukim]
    kampong = rng.choice(mukim_data["kampongs"])

    # Select postal code from mukim's postcodes
    postal_code = str(rng.choice(mukim_data["postcodes"]))

    gender = rng.choice(["male", "female"])
    birthday = _generate_bn_dob(rng, 25, 65)
    full_name = _generate_bn_name(rng, gender)

    phone = _generate_bn_phone(rng)

    # Generate street address (kampong-based, can include house numbers)
    street_formats = [
        kampong,
        f"No. {rng.randint(1, 500)}, {kampong}",
        f"Simpang {rng.randint(1, 50)}, Jalan {rng.choice(['Tutong', 'Gadong', 'Berakas', 'Kiulap'])}, {kampong}",
        f"Kampong {kampong.split()[-1] if 'Kampong' in kampong else kampong}",
    ]

    if rng.random() < 0.4:
        # Include house number
        house_number = rng.randint(1, 500)
        street_address = f"No. {house_number}, {kampong}"
    else:
        street_address = rng.choice(street_formats)

    profile = {
        "country_iso_code": "BN",
        "country_name": get_country_name("BN"),
        "full_name": full_name,
        "city": mukim,
        "state_or_region": district,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }

    # National ID (IC) is optional (35% chance) – not for signup, only for KYC
    if rng.random() < 0.35:
        profile["national_id"] = _generate_bn_ic(rng)

    if not _validate_bn_profile(profile):
        raise RuntimeError("BN profile generation failed validation unexpectedly.")

    return profile


# Export postcode ranges for compatibility (district-level ranges)
BN_POSTCODE_RANGES: Dict[str, Any] = {
    district: data["postcode_ranges"] for district, data in BN_ADMIN.items()
}

