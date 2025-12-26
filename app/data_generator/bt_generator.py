"""
Bhutan (BT) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing dzongkhags/gewogs/villages)
- Dzongkhag -> postal code (optional/nullable, no standard postal code system)
- Landmark-based address validation
- Deterministic via seed (same seed => same output)

NOTE: Bhutan is "small, unique & culturally sensitive" market:
- Phone rules are country-specific (+975, 8 digits after +975, mobile prefixes: 17, 77)
- Address format is landmark-based (Dzongkhag -> Gewog -> Village -> House name/Landmark)
- Name supports Dzongkha (Tibetan script) + Latin, typically 1–2 words, NO family name
- Postal code does NOT exist (optional/nullable, users may enter 00000 or area name)
- National ID (CID) exists but optional (11 digits, not for signup)
"""
import random
from typing import Dict, Any, Optional
from datetime import date, datetime

from .base import get_country_name


# Bhutan administrative hierarchy (Dzongkhag -> Gewog -> Village)
# Bhutan has NO standard postal code system - postal_code is optional/nullable
BT_ADMIN: Dict[str, Dict[str, Any]] = {
    "Thimphu": {
        "gewogs": {
            "Chang": {
                "villages": [
                    "Changzamtog", "Motithang", "Changangkha", "Zilukha", "Babesa",
                ],
            },
            "Kawang": {
                "villages": [
                    "Taba", "Jungshina", "Dechencholing", "Lungtenphu",
                ],
            },
            "Lingzhi": {
                "villages": [
                    "Lingzhi", "Soe", "Naro",
                ],
            },
        },
    },
    "Paro": {
        "gewogs": {
            "Doga": {
                "villages": [
                    "Paro Town", "Shaba", "Dopshari", "Tsento",
                ],
            },
            "Lungnyi": {
                "villages": [
                    "Lungnyi", "Dopshari", "Shaba",
                ],
            },
            "Wangchang": {
                "villages": [
                    "Wangchang", "Dopshari",
                ],
            },
        },
    },
    "Punakha": {
        "gewogs": {
            "Chhubu": {
                "villages": [
                    "Punakha", "Lobesa", "Talo", "Shengana",
                ],
            },
            "Goenshari": {
                "villages": [
                    "Goenshari", "Gasa",
                ],
            },
        },
    },
    "Wangdue Phodrang": {
        "gewogs": {
            "Dangchu": {
                "villages": [
                    "Wangdue Phodrang", "Phobjikha", "Gangtey",
                ],
            },
            "Gangtey": {
                "villages": [
                    "Gangtey", "Phobjikha",
                ],
            },
        },
    },
    "Chukha": {
        "gewogs": {
            "Bongo": {
                "villages": [
                    "Chukha", "Phuentsholing", "Darla",
                ],
            },
            "Dungna": {
                "villages": [
                    "Dungna", "Phuentsholing",
                ],
            },
        },
    },
    "Samtse": {
        "gewogs": {
            "Samtse": {
                "villages": [
                    "Samtse", "Dewathang", "Gomtu",
                ],
            },
            "Tendu": {
                "villages": [
                    "Tendu", "Dewathang",
                ],
            },
        },
    },
    "Sarpang": {
        "gewogs": {
            "Chuzagang": {
                "villages": [
                    "Sarpang", "Gelephu", "Dagapela",
                ],
            },
            "Dekiling": {
                "villages": [
                    "Dekiling", "Gelephu",
                ],
            },
        },
    },
}


# Dzongkha + Latin names dataset (typically 1–2 words, NO family name)
# Names are given by Lama, typically single or two-word names
# IMPORTANT: Do NOT assume family names or split first/last
BT_NAMES = {
    "male": [
        # Latin transliterations (common in forms)
        "Karma", "Tenzin", "Dorji", "Sonam", "Pema", "Jigme", "Tashi", "Namgay",
        "Ugyen", "Kinley", "Tshewang", "Dawa", "Phuntsho", "Lhakpa", "Sangay",
        "Norbu", "Wangchuk", "Thinley", "Rinzin", "Yeshey", "Kinzang", "Lhendup",
        # Dzongkha names (Tibetan script would be used, but Latin transliteration common)
        "ཀརྨ་", "བསྟན་འཛིན་", "རྡོ་རྗེ་", "བསོད་ནམས་",
    ],
    "female": [
        # Latin transliterations (common in forms)
        "Dechen", "Yangchen", "Choden", "Pema", "Dema", "Tashi", "Sonam", "Lhamo",
        "Dolma", "Chimi", "Karma", "Tenzin", "Wangmo", "Lhamo", "Dema", "Yangzom",
        "Choki", "Kunzang", "Tshering", "Dawa", "Phuntsho", "Sangay", "Yeshey",
        # Dzongkha names (Tibetan script would be used, but Latin transliteration common)
        "བདེ་ཆེན་", "དབྱངས་ཅན་", "ཆོས་ལྡན་",
    ],
}


# Bhutan mobile phone format: +97517XXXXXX or +97577XXXXXX (8 digits after +975)
# Domestic: 17XXXXXX or 77XXXXXX (8 digits starting with 17 or 77)
# International: +97517XXXXXX or +97577XXXXXX (8 digits after +975)
# Mobile prefixes: 17 (B-Mobile), 77 (TashiCell)
# Common mistakes:
# - +975017... (extra 0) - should be +97517... or +97577...
# - 00975... (not normalized) - should be +975...
# - Missing +975 prefix
# - Validate like India (+91) - WRONG


def _generate_bt_phone(rng: random.Random) -> str:
    """
    Generate Bhutan phone number: +97517XXXXXX or +97577XXXXXX (8 digits after +975).
    Mobile prefixes: 17 (B-Mobile), 77 (TashiCell).
    """
    # Mobile prefix (first two digits after +975, must be 17 or 77)
    mobile_prefix = rng.choice(["17", "77"])
    # Remaining 6 digits
    rest = "".join(str(rng.randint(0, 9)) for _ in range(6))
    return f"+975{mobile_prefix}{rest}"


def _generate_bt_name(rng: random.Random, gender: str) -> str:
    """
    Generate Bhutan name - Dzongkha + Latin, typically 1–2 words, NO family name.
    Names are given by Lama, typically single or two-word names.
    IMPORTANT: Do NOT assume family names or split first/last.
    """
    # 60% chance of single word name (very common in Bhutan)
    if rng.random() < 0.6:
        return rng.choice(BT_NAMES["male"] if gender == "male" else BT_NAMES["female"])

    # 40% chance of two-word name (still no family name, just compound name)
    first = rng.choice(BT_NAMES["male"] if gender == "male" else BT_NAMES["female"])
    second = rng.choice(BT_NAMES["male"] if gender == "male" else BT_NAMES["female"])
    return f"{first} {second}"


def _generate_bt_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _generate_bt_cid(rng: random.Random) -> str:
    """
    Generate Bhutan Citizenship ID Number (CID) - 11 digits.
    """
    return "".join(str(rng.randint(0, 9)) for _ in range(11))


def _validate_bt_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for BT profiles.
    Returns True if profile is valid, False if should be rejected.

    Validation rules based on Bhutan standards:
    - Full Name: Dzongkha (Tibetan script) + Latin, 1–80 characters (typically 1–2 words, NO family name)
    - Dzongkhag: Must be in BT_ADMIN
    - City (Gewog): Must belong to dzongkhag
    - Postal Code: OPTIONAL (Bhutan has NO standard postal code system)
      Accept: "", "00000", "N/A", "NA", or area name
    - Phone: +97517XXXXXX or +97577XXXXXX (8 digits after +975, prefixes: 17, 77)
      Common mistakes: +975017... (extra 0), 00975... (not normalized), missing +975
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18
    - Street: Landmark-based address validation
    - National ID (CID): Optional field (11 digits, not for signup)
    """
    import re
    from datetime import datetime, date

    # Rule 1: Full Name – Dzongkha (Tibetan script) + Latin, 1–80 chars, typically 1–2 words
    # CRITICAL: Do NOT require last name or assume family name
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 1 or len(full_name) > 80:
        return False

    # Allow Latin letters + Dzongkha/Tibetan script (Unicode \u0F00-\u0FFF) + spaces
    if not re.match(r"^[A-Za-z\u0F00-\u0FFF\s]{1,80}$", full_name):
        return False

    # Must have 1-2 words (typically, but allow up to 3 for edge cases)
    words = full_name.split()
    if len(words) < 1 or len(words) > 3:
        return False

    # Rule 2: Dzongkhag exists
    dzongkhag = str(profile.get("state_or_region", "")).strip()
    if dzongkhag not in BT_ADMIN:
        return False

    # Rule 3: City (Gewog) exists in dzongkhag
    city = str(profile.get("city", "")).strip()
    if city not in BT_ADMIN[dzongkhag]["gewogs"]:
        return False

    # Rule 4: Postal Code – OPTIONAL (Bhutan has NO standard postal code)
    # Accept: "", "00000", "N/A", "NA", or area name
    postal_code = str(profile.get("postal_code", "")).strip()
    if postal_code:
        # If provided, accept common placeholder values or area name
        postal_upper = postal_code.upper()
        if postal_upper in ("N/A", "NA", "00000", "0000"):
            pass  # Valid placeholder
        elif len(postal_code) <= 50:  # Allow area name (reasonable length)
            pass  # Valid area name
        else:
            # Reject invalid formats
            return False
    # Empty postal code is valid (optional)

    # Rule 5: Street – Landmark-based address validation
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 3:
        return False

    # Allow Latin letters, Dzongkha script, numbers, spaces, commas, etc.
    if not re.match(r"^[A-Za-z\u0F00-\u0FFF0-9\s/.,-]{3,200}$", street_address):
        return False

    # Rule 6: Phone – Must be +97517XXXXXX or +97577XXXXXX (8 digits after +975)
    # CRITICAL: NO leading 0 after +975 (common mistake: +975017... should be +97517...)
    phone = str(profile.get("phone", "")).strip()

    # Normalize: Remove 00975 prefix if present (convert to +975)
    if phone.startswith("00975"):
        phone = "+975" + phone[5:]

    if not phone.startswith("+975"):
        return False

    # Extract digits after +975
    phone_digits = phone[4:].replace(" ", "").replace("-", "")

    # Must be 8 digits total after +975
    if len(phone_digits) != 8 or not phone_digits.isdigit():
        return False

    # First two digits after +975 must be 17 or 77 (mobile prefixes)
    # CRITICAL: Must NOT start with 0 (common mistake: +975017...)
    if phone_digits[:2] not in ["17", "77"]:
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

    # Rule 8: National ID (CID) – Optional field (11 digits)
    national_id = profile.get("national_id", "")
    national_id = national_id.strip() if isinstance(national_id, str) else ""

    if national_id:
        if not national_id.isdigit() or len(national_id) != 11:
            return False

    return True


def generate_bt_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    dzongkhag = rng.choice(list(BT_ADMIN.keys()))
    dzongkhag_data = BT_ADMIN[dzongkhag]

    gewog = rng.choice(list(dzongkhag_data["gewogs"].keys()))
    gewog_data = dzongkhag_data["gewogs"][gewog]
    village = rng.choice(gewog_data["villages"])

    gender = rng.choice(["male", "female"])
    birthday = _generate_bt_dob(rng, 25, 65)
    full_name = _generate_bt_name(rng, gender)

    phone = _generate_bt_phone(rng)

    # Postal code: Optional (85% chance of empty, 15% chance of placeholder or area name)
    if rng.random() < 0.85:
        postal_code = ""
    else:
        if rng.random() < 0.5:
            postal_code = rng.choice(["00000", "N/A"])
        else:
            # Area name
            postal_code = village

    # Generate street address (landmark-based, house numbers optional)
    street_formats = [
        village,
        f"House No. {rng.randint(1, 500)}, {village}",
        f"Near {rng.choice(['Dzong', 'Temple', 'School', 'Market'])}, {village}",
        f"{village}, Near {rng.choice(['Paro Dzong', 'Thimphu Dzong', 'Punakha Dzong'])}",
    ]

    if rng.random() < 0.3:
        # Include house number
        house_number = rng.randint(1, 500)
        street_address = f"House No. {house_number}, {village}"
    else:
        street_address = rng.choice(street_formats)

    profile = {
        "country_iso_code": "BT",
        "country_name": get_country_name("BT"),
        "full_name": full_name,
        "city": gewog,
        "state_or_region": dzongkhag,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }

    # National ID (CID) is optional (30% chance) – not for signup, only for KYC
    if rng.random() < 0.3:
        profile["national_id"] = _generate_bt_cid(rng)

    if not _validate_bt_profile(profile):
        raise RuntimeError("BT profile generation failed validation unexpectedly.")

    return profile


# Export postcode ranges for compatibility (empty dict - postal codes are optional and not standardized)
BT_POSTCODE_RANGES: Dict[str, Any] = {}

