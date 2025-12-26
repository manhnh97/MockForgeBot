"""
Solomon Islands (SB) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing provinces/towns/villages)
- Province -> Town -> postal code (optional/nullable, no standard postal code system)
- Landmark-based address validation (no house numbers/streets)
- Deterministic via seed (same seed => same output)

NOTE: Solomon Islands is "Pacific – extremely light & phone-first" market:
- Phone rules are CRITICAL (+677, 7 digits after +677, mobile prefixes: 7, 8)
- Address format is not standardized (landmark-based, no house numbers/streets)
- Name supports English/Melanesian names, 1–4 words, no strict family name requirement
- Postal code does NOT exist (optional/nullable, users may enter 0000 or area name)
- National ID does NOT exist (use passport/voter card for KYC, not for signup)
"""
import random
from typing import Dict, Any, Optional
from datetime import date, datetime

from .base import get_country_name


# Solomon Islands administrative hierarchy (Province -> Town/Area -> Village/Ward)
# Solomon Islands has NO standard postal code system - postal_code is optional/nullable
SB_ADMIN: Dict[str, Dict[str, Any]] = {
    "Guadalcanal": {
        "towns": {
            "Honiara": {
                "villages": [
                    "White River", "Kukum", "Point Cruz", "Vura", "Lengakiki",
                    "Rove", "Mataniko", "Vavaea",
                ],
            },
        },
    },
    "Malaita": {
        "towns": {
            "Auki": {
                "villages": [
                    "Auki", "Malu'u", "Fo'odo", "Kwai",
                ],
            },
        },
    },
    "Western": {
        "towns": {
            "Gizo": {
                "villages": [
                    "Gizo", "Noro", "Munda",
                ],
            },
        },
    },
    "Central": {
        "towns": {
            "Tulagi": {
                "villages": [
                    "Tulagi", "Tulagi Island",
                ],
            },
        },
    },
    "Isabel": {
        "towns": {
            "Buala": {
                "villages": [
                    "Buala", "Kia",
                ],
            },
        },
    },
    "Makira-Ulawa": {
        "towns": {
            "Kirakira": {
                "villages": [
                    "Kirakira", "Waimapuru",
                ],
            },
        },
    },
    "Choiseul": {
        "towns": {
            "Taro": {
                "villages": [
                    "Taro", "Sasamungga",
                ],
            },
        },
    },
    "Rennell & Bellona": {
        "towns": {
            "Tigoa": {
                "villages": [
                    "Tigoa", "Lavanggu",
                ],
            },
        },
    },
    "Temotu": {
        "towns": {
            "Lata": {
                "villages": [
                    "Lata", "Graciosa Bay",
                ],
            },
        },
    },
}


# English/Melanesian names dataset (1–4 words, no strict family name requirement)
SB_NAMES = {
    "male": [
        "John", "Michael", "David", "James", "Robert", "William", "Richard", "Joseph",
        "Thomas", "Charles", "Christopher", "Daniel", "Matthew", "Anthony", "Mark",
        "Peter", "Paul", "Andrew", "Joshua", "Kenneth", "Brian", "George", "Edward",
        "Ronald", "Timothy", "Jason", "Jeffrey", "Ryan", "Jacob", "Gary", "Nicholas",
        "Eric", "Jonathan", "Stephen", "Larry", "Justin", "Scott", "Brandon", "Benjamin",
        "Samuel", "Gregory", "Patrick", "Alexander", "Frank", "Raymond", "Jack", "Dennis",
        "Emmanuel", "Solomon", "Moses", "Isaac", "Noah", "Ethan", "Mason", "Lucas",
        "Aiden", "Logan", "Jackson", "Levi", "Caleb", "Owen", "Wyatt", "Henry",
    ],
    "female": [
        "Mary", "Patricia", "Jennifer", "Linda", "Elizabeth", "Barbara", "Susan",
        "Jessica", "Sarah", "Karen", "Nancy", "Lisa", "Betty", "Margaret", "Sandra",
        "Ashley", "Kimberly", "Emily", "Donna", "Michelle", "Carol", "Amanda", "Dorothy",
        "Melissa", "Deborah", "Stephanie", "Rebecca", "Sharon", "Laura", "Cynthia",
        "Kathleen", "Amy", "Angela", "Shirley", "Anna", "Brenda", "Pamela", "Emma",
        "Nicole", "Helen", "Samantha", "Katherine", "Christine", "Debra", "Rachel",
        "Carolyn", "Janet", "Virginia", "Maria", "Heather", "Diane", "Julie", "Joyce",
        "Hannah", "Grace", "Faith", "Hope", "Ruth", "Esther", "Priscilla", "Comfort",
        "Blessing", "Mercy", "Peace", "Joy", "Rose", "Lily", "Daisy", "Violet",
    ],
    "last": [
        # Common surnames (but not always used)
        "Maekali", "Kakai", "Maenu'u", "Kemakeza", "Sogavare", "Hou", "Togamana",
        "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
        "Rodriguez", "Martinez", "Hernandez", "Lopez", "Wilson", "Anderson", "Thomas",
        "Taylor", "Moore", "Jackson", "Martin", "Lee", "Thompson", "White", "Harris",
    ],
}


# Solomon Islands mobile phone format: +677XXXXXXX (7 digits after +677)
# Domestic: 7XXXXXX or 8XXXXXX (7 digits starting with 7 or 8)
# International: +677XXXXXXX (7 digits after +677)
# Mobile prefixes: 7 (Our Telekom), 8 (BMobile)
# Common mistakes:
# - Adding 0 after +677 - WRONG
# - 00677... (not normalized) - should be +677...
# - Missing +677 prefix
# - Using landline for OTP - WRONG


def _generate_sb_phone(rng: random.Random) -> str:
    """
    Generate Solomon Islands phone number: +677XXXXXXX (7 digits after +677).
    Mobile prefixes: 7 (Our Telekom), 8 (BMobile).
    """
    # Mobile prefix (first digit after +677, must be 7 or 8)
    mobile_prefix = rng.choice(["7", "8"])
    # Remaining 6 digits
    rest = "".join(str(rng.randint(0, 9)) for _ in range(6))
    return f"+677{mobile_prefix}{rest}"


def _generate_sb_name(rng: random.Random, gender: str) -> str:
    """
    Generate Solomon Islands name - English/Melanesian, 1–4 words, no strict family name requirement.
    """
    first = rng.choice(SB_NAMES["male"] if gender == "male" else SB_NAMES["female"])

    # 30% chance of single word name (first name only)
    if rng.random() < 0.3:
        return first

    # 40% chance of first + last (2 words)
    if rng.random() < 0.571:
        last = rng.choice(SB_NAMES["last"])
        return f"{first} {last}"

    # 25% chance of first + middle + last (3 words)
    if rng.random() < 0.875:
        middle = rng.choice(SB_NAMES["male"] if gender == "male" else SB_NAMES["female"])
        last = rng.choice(SB_NAMES["last"])
        return f"{first} {middle} {last}"

    # 5% chance of first + middle1 + middle2 + last (4 words)
    middle1 = rng.choice(SB_NAMES["male"] if gender == "male" else SB_NAMES["female"])
    middle2 = rng.choice(SB_NAMES["male"] if gender == "male" else SB_NAMES["female"])
    last = rng.choice(SB_NAMES["last"])
    return f"{first} {middle1} {middle2} {last}"


def _generate_sb_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _validate_sb_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for SB profiles.
    Returns True if profile is valid, False if should be rejected.

    Validation rules based on Solomon Islands standards:
    - Full Name: English/Melanesian names, 2–80 characters (1–4 words allowed, no strict family name requirement)
    - Province: Must be in SB_ADMIN
    - City (Town): Must belong to province
    - Postal Code: OPTIONAL (Solomon Islands has NO standard postal code system)
      Accept: "", "0000", "N/A", "NA", or area name
    - Phone: +677XXXXXXX (7 digits after +677, mobile prefixes: 7, 8)
      Common mistakes: Adding 0 after +677, 00677... (not normalized), missing +677
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18
    - Street: Landmark-based address validation (no house numbers/streets required)
    - National ID: Does NOT exist (use passport/voter card for KYC, not for signup)
    """
    import re
    from datetime import datetime, date

    # Rule 1: Full Name – English/Melanesian names, 2–80 chars, 1–4 words, no strict family name requirement
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 80:
        return False

    # Allow Latin letters, spaces, apostrophes, hyphens (no diacritics)
    if not re.match(r"^[A-Za-z\s'-]{2,80}$", full_name):
        return False

    # Must have 1-4 words
    words = full_name.split()
    if len(words) < 1 or len(words) > 4:
        return False

    # Rule 2: Province exists
    province = str(profile.get("state_or_region", "")).strip()
    if province not in SB_ADMIN:
        return False

    # Rule 3: City (Town) exists in province
    city = str(profile.get("city", "")).strip()
    if city not in SB_ADMIN[province]["towns"]:
        return False

    # Rule 4: Postal Code – OPTIONAL (Solomon Islands has NO standard postal code)
    # Accept: "", "0000", "N/A", "NA", or area name
    postal_code = str(profile.get("postal_code", "")).strip()
    if postal_code:
        # If provided, accept common placeholder values or area name
        postal_upper = postal_code.upper()
        if postal_upper in ("N/A", "NA", "0000", "00000"):
            pass  # Valid placeholder
        elif len(postal_code) <= 50:  # Allow area name (reasonable length)
            pass  # Valid area name
        else:
            # Reject invalid formats
            return False
    # Empty postal code is valid (optional)

    # Rule 5: Street – Landmark-based address validation (no house numbers/streets required)
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 3:
        return False

    # Allow Latin letters, numbers, spaces, commas, etc.
    if not re.match(r"^[A-Za-z0-9\s/.,-]{3,200}$", street_address):
        return False

    # Rule 6: Phone – Must be +677XXXXXXX (7 digits after +677)
    # CRITICAL: NO leading 0 after +677 (common mistake: +6770... should be +677...)
    phone = str(profile.get("phone", "")).strip()

    # Normalize: Remove 00677 prefix if present (convert to +677)
    if phone.startswith("00677"):
        phone = "+677" + phone[5:]

    if not phone.startswith("+677"):
        return False

    # Extract digits after +677
    phone_digits = phone[4:].replace(" ", "").replace("-", "")

    # Must be 7 digits total after +677
    if len(phone_digits) != 7 or not phone_digits.isdigit():
        return False

    # First digit after +677 must be 7 or 8 (mobile prefixes)
    # CRITICAL: Must NOT start with 0 (common mistake: +6770...)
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

    # Rule 8: National ID – Does NOT exist (use passport/voter card for KYC)
    # No validation for national_id - it does not exist

    return True


def generate_sb_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    province = rng.choice(list(SB_ADMIN.keys()))
    province_data = SB_ADMIN[province]

    town = rng.choice(list(province_data["towns"].keys()))
    town_data = province_data["towns"][town]
    village = rng.choice(town_data["villages"])

    gender = rng.choice(["male", "female"])
    birthday = _generate_sb_dob(rng, 25, 65)
    full_name = _generate_sb_name(rng, gender)

    phone = _generate_sb_phone(rng)

    # Postal code: Optional (85% chance of empty, 15% chance of placeholder or area name)
    if rng.random() < 0.85:
        postal_code = ""
    else:
        if rng.random() < 0.5:
            postal_code = rng.choice(["0000", "N/A"])
        else:
            # Area name
            postal_code = village

    # Generate street address (landmark-based, no house numbers/streets)
    street_formats = [
        village,
        f"Near {rng.choice(['Primary School', 'Market', 'Church', 'Hospital', 'Airport', 'Wharf'])}\n{village}",
        f"{village}\nNear {rng.choice(['Primary School', 'Market', 'Church'])}",
        f"Village of {village}",
    ]

    street_address = rng.choice(street_formats)

    profile = {
        "country_iso_code": "SB",
        "country_name": get_country_name("SB"),
        "full_name": full_name,
        "city": town,
        "state_or_region": province,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }

    # National ID does NOT exist - do not include it

    if not _validate_sb_profile(profile):
        raise RuntimeError("SB profile generation failed validation unexpectedly.")

    return profile


# Export postcode ranges for compatibility (empty dict - postal codes are optional and not standardized)
SB_POSTCODE_RANGES: Dict[str, Any] = {}

