"""
Tuvalu (TV) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing islands/villages)
- Island -> Village -> Landmark-based address (no street numbers)
- NO postal code (Tuvalu does not have postal codes)
- Deterministic via seed (same seed => same output)

NOTE: Tuvalu is an "extreme edge-case" market:
- Phone rules are country-specific (+688, 5 digits after +688, mobile starts with 2 or 7)
- Address format is landmark-based (Island -> Village -> Landmark, no street/house numbers)
- Name supports Polynesian/English (1-3 words, no accents, no strict family name)
- Postal code does NOT exist (should be empty/nullable, not validated)
- National ID does NOT exist (not required for signup, only passport for KYC)
- Minimal required fields, soft validation, normalize phone strictly
"""
import random
from typing import Dict, Any, Optional
from datetime import date, datetime

from .base import get_country_name


# Tuvalu administrative hierarchy (Island -> Village -> Landmark)
# Tuvalu does NOT have postal codes
TV_ADMIN: Dict[str, Dict[str, Any]] = {
    "Funafuti": {
        "is_capital": True,
        "villages": {
            "Vaiaku": {
                "landmarks": [
                    "Near Catholic Church",
                    "Near Government Building",
                    "Near Airport",
                    "Near Hospital",
                    "Near School",
                    "Near Market",
                ],
            },
            "Fongafale": {
                "landmarks": [
                    "Near Lagoon",
                    "Near Beach",
                    "Near Community Hall",
                    "Near Church",
                ],
            },
            "Senala": {
                "landmarks": [
                    "Near Main Road",
                    "Near Community Center",
                ],
            },
        },
    },
    "Nanumea": {
        "is_capital": False,
        "villages": {
            "Nanumea Village": {
                "landmarks": [
                    "Near Church",
                    "Near School",
                    "Near Beach",
                    "Near Lagoon",
                ],
            },
        },
    },
    "Nanumanga": {
        "is_capital": False,
        "villages": {
            "Nanumanga Village": {
                "landmarks": [
                    "Near Church",
                    "Near School",
                    "Near Community Hall",
                ],
            },
        },
    },
    "Niutao": {
        "is_capital": False,
        "villages": {
            "Niutao Village": {
                "landmarks": [
                    "Near Church",
                    "Near School",
                    "Near Beach",
                ],
            },
        },
    },
    "Nui": {
        "is_capital": False,
        "villages": {
            "Nui Village": {
                "landmarks": [
                    "Near Church",
                    "Near School",
                    "Near Lagoon",
                ],
            },
        },
    },
    "Nukufetau": {
        "is_capital": False,
        "villages": {
            "Nukufetau Village": {
                "landmarks": [
                    "Near Church",
                    "Near School",
                    "Near Beach",
                ],
            },
        },
    },
    "Nukulaelae": {
        "is_capital": False,
        "villages": {
            "Nukulaelae Village": {
                "landmarks": [
                    "Near Church",
                    "Near School",
                    "Near Lagoon",
                ],
            },
        },
    },
    "Vaitupu": {
        "is_capital": False,
        "villages": {
            "Vaitupu Village": {
                "landmarks": [
                    "Near Church",
                    "Near School",
                    "Near Community Hall",
                    "Near Beach",
                ],
            },
        },
    },
}


# Polynesian/English names dataset (1-3 words, no accents, no strict family name)
TV_NAMES = {
    "male": [
        "Tau", "Tevita", "Tomasi", "Ioane", "Sione", "Mose", "Pita", "Sami",
        "Lopeti", "Siale", "Filipe", "Mika", "Paula", "Sio", "Tevita", "Latu",
        "John", "Michael", "David", "James", "Robert", "William", "Peter", "Paul",
        "Mark", "Luke", "Matthew", "Thomas", "Joseph", "Daniel",
    ],
    "female": [
        "Losa", "Mele", "Sela", "Ana", "Malia", "Sina", "Luse", "Fusi",
        "Lata", "Sela", "Malia", "Ana", "Losa", "Mele", "Sina", "Luse",
        "Mary", "Elizabeth", "Sarah", "Anna", "Maria", "Susan", "Linda", "Patricia",
        "Jennifer", "Lisa", "Karen", "Nancy", "Betty", "Helen",
    ],
    "last": [
        "Tau", "Tevita", "Tomasi", "Ioane", "Sione", "Mose", "Pita", "Sami",
        "Lopeti", "Siale", "Filipe", "Mika", "Paula", "Sio", "Latu",
        "Smith", "Johnson", "Williams", "Brown", "Jones", "Lee", "Wilson", "Taylor",
        "Anderson", "Thomas", "Jackson", "White", "Harris", "Martin",
    ],
}


# Tuvalu mobile phone format: +6882XXXX or +6887XXXX (5 digits after +688)
# Domestic: 2XXXX or 7XXXX (5 digits starting with 2 or 7)
# International: +6882XXXX or +6887XXXX (5 digits after +688)
# Common mistakes:
# - +6880... (extra 0) - should be +6882... or +6887...
# - 00688... (not normalized) - should be +688...
# - Missing +688 prefix
# - Validate like Fiji (+679) - WRONG
# - Phone too long (more than 5 digits after +688)


def _generate_tv_phone(rng: random.Random) -> str:
    """
    Generate Tuvalu phone number: +6882XXXX or +6887XXXX (5 digits after +688).
    Mobile starts with 2 or 7.
    """
    # Mobile prefix (first digit after +688, must be 2 or 7)
    mobile_prefix = rng.choice(["2", "7"])
    # Remaining 4 digits
    rest = "".join(str(rng.randint(0, 9)) for _ in range(4))
    return f"+688{mobile_prefix}{rest}"


def _generate_tv_name(rng: random.Random, gender: str) -> str:
    """
    Generate Tuvalu name - Polynesian/English, 1-3 words, no accents, no strict family name.
    """
    first = rng.choice(TV_NAMES["male"] if gender == "male" else TV_NAMES["female"])

    # 20% chance of single word name (first name only)
    if rng.random() < 0.20:
        return first

    # 50% chance of first + last (2 words)
    if rng.random() < 0.714:
        last = rng.choice(TV_NAMES["last"])
        return f"{first} {last}"

    # 30% chance of first + middle + last (3 words)
    middle = rng.choice(TV_NAMES["male"] if gender == "male" else TV_NAMES["female"])
    last = rng.choice(TV_NAMES["last"])
    return f"{first} {middle} {last}"


def _generate_tv_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _validate_tv_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for TV profiles.
    Returns True if profile is valid, False if should be rejected.

    Validation rules based on Tuvalu standards:
    - Full Name: Polynesian/English (1-3 words), 1-80 characters, no accents
    - Island: Must be in TV_ADMIN
    - City (Village): Must belong to island
    - Postal Code: NOT REQUIRED (Tuvalu does not have postal codes, should be empty/nullable)
    - Phone: +6882XXXX or +6887XXXX (5 digits after +688, starts with 2 or 7)
      Common mistakes: +6880... (extra 0), 00688... (not normalized), missing +688
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18
    - Street: Landmark-based address (no street numbers, no house numbers)
    - National ID: NOT REQUIRED (does not exist, only passport for KYC)
    """
    import re
    from datetime import datetime, date

    # Rule 1: Full Name – Polynesian/English, 1-80 chars, 1-3 words, no accents
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 1 or len(full_name) > 80:
        return False

    # Allow Latin letters + spaces + apostrophes + hyphens (no accents)
    if not re.match(r"^[A-Za-z\s'-]{1,80}$", full_name):
        return False

    # Must have 1-3 words
    words = full_name.split()
    if len(words) < 1 or len(words) > 3:
        return False

    # Rule 2: Island exists
    island = str(profile.get("state_or_region", "")).strip()
    if island not in TV_ADMIN:
        return False

    # Rule 3: City (Village) exists in island
    city = str(profile.get("city", "")).strip()
    island_data = TV_ADMIN[island]
    if city not in island_data["villages"]:
        return False

    # Rule 4: Postal Code – NOT REQUIRED (Tuvalu does not have postal codes)
    # Should be empty, "0000", "N/A", or nullable
    postal_code = str(profile.get("postal_code", "")).strip()
    # Allow empty, "0000", "N/A", or None
    if postal_code and postal_code not in ["0000", "N/A", "n/a", "NA", "na"]:
        # If provided, it should be one of the accepted placeholder values
        # But we don't reject if it's empty (which is the correct case)
        pass

    # Rule 5: Street – Landmark-based address (no street numbers, no house numbers)
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 3:
        return False

    # Allow Latin letters, numbers, spaces, commas, etc. (landmark-based)
    if not re.match(r"^[A-Za-z0-9\s/.,-]{3,200}$", street_address):
        return False

    # Rule 6: Phone – Must be +6882XXXX or +6887XXXX (5 digits after +688)
    # CRITICAL: NO leading 0 after +688 (common mistake: +6880... should be +6882... or +6887...)
    phone = str(profile.get("phone", "")).strip()

    # Normalize: Remove 00688 prefix if present (convert to +688)
    if phone.startswith("00688"):
        phone = "+688" + phone[5:]

    if not phone.startswith("+688"):
        return False

    # Extract digits after +688
    phone_digits = phone[4:].replace(" ", "").replace("-", "")

    # Must be 5 digits total after +688
    if len(phone_digits) != 5 or not phone_digits.isdigit():
        return False

    # First digit after +688 must be 2 or 7 (mobile prefix)
    # CRITICAL: Must NOT start with 0 (common mistake: +6880...)
    if phone_digits[0] not in ["2", "7"]:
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

    # Rule 8: National ID – NOT REQUIRED (does not exist, only passport for KYC)
    # We don't validate national_id field as it doesn't exist in Tuvalu

    return True


def generate_tv_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    island = rng.choice(list(TV_ADMIN.keys()))
    island_data = TV_ADMIN[island]

    village = rng.choice(list(island_data["villages"].keys()))
    village_data = island_data["villages"][village]
    landmark = rng.choice(village_data["landmarks"])

    # Tuvalu does NOT have postal codes
    # Use empty string or "0000" or "N/A" as placeholder (30% chance of "0000", 10% "N/A", 60% empty)
    postal_code_choice = rng.random()
    if postal_code_choice < 0.30:
        postal_code = "0000"
    elif postal_code_choice < 0.40:
        postal_code = "N/A"
    else:
        postal_code = ""  # Empty is the most correct

    gender = rng.choice(["male", "female"])
    birthday = _generate_tv_dob(rng, 25, 65)
    full_name = _generate_tv_name(rng, gender)

    phone = _generate_tv_phone(rng)

    # Generate landmark-based address (no street numbers, no house numbers)
    address_formats = [
        landmark,
        f"{landmark}\n{village}",
        f"{landmark}\n{village}\n{island}",
        f"Village of {village}\n{island} Island",
    ]

    street_address = rng.choice(address_formats)

    profile = {
        "country_iso_code": "TV",
        "country_name": get_country_name("TV"),
        "full_name": full_name,
        "city": village,
        "state_or_region": island,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }

    # National ID does NOT exist in Tuvalu (not included in profile)

    if not _validate_tv_profile(profile):
        raise RuntimeError("TV profile generation failed validation unexpectedly.")

    return profile


# Export empty postcode ranges for compatibility (Tuvalu does not have postal codes)
TV_POSTCODE_RANGES: Dict[str, Any] = {}

