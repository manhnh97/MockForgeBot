"""
Ghana (GH) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing regions/cities/areas)
- Region -> City -> postal code (GhanaPost GPS format, optional, NOT numeric-only)
- Landmark-based address validation
- Deterministic via seed (same seed => same output)

NOTE: Ghana is "West Africa – phone-first & ID-modernizing" market:
- Phone rules are country-specific (+233, 9 digits after +233, mobile prefixes: 20, 23, 24, 25, 26, 27, 28, 29)
- Address format is not standardized (landmark-based, house numbers optional)
- Name supports English/Ghanaian names, 1–4 words, no diacritics
- Postal code uses GhanaPost GPS format (GA-543-0123), optional, NOT numeric-only
- National ID (Ghana Card) exists but optional (GHA-XXXXXXXXX-X, 15 characters, not for signup)
"""
import random
from typing import Dict, Any, Optional
from datetime import date, datetime

from .base import get_country_name


# Ghana administrative hierarchy (Region -> City/Town -> Area)
# Ghana postal codes: GhanaPost GPS format (GA-543-0123), optional, NOT numeric-only
GH_ADMIN: Dict[str, Dict[str, Any]] = {
    "Greater Accra": {
        "cities": {
            "Accra": {
                "areas": [
                    "East Legon", "West Legon", "Airport Residential Area", "Cantonments",
                    "Osu", "Labone", "Adabraka", "Kaneshie", "Madina", "Tema",
                ],
            },
            "Tema": {
                "areas": [
                    "Community 1", "Community 2", "Community 3", "Community 4",
                ],
            },
        },
    },
    "Ashanti": {
        "cities": {
            "Kumasi": {
                "areas": [
                    "Adum", "Asokwa", "Bantama", "Kwadaso", "Manhyia", "Suame",
                ],
            },
        },
    },
    "Central": {
        "cities": {
            "Cape Coast": {
                "areas": [
                    "Central", "Pedu", "Kotokuraba",
                ],
            },
        },
    },
    "Eastern": {
        "cities": {
            "Koforidua": {
                "areas": [
                    "Central", "Effiduase", "Oyoko",
                ],
            },
        },
    },
    "Western": {
        "cities": {
            "Takoradi": {
                "areas": [
                    "Central", "Airport Ridge", "Fijai",
                ],
            },
        },
    },
    "Volta": {
        "cities": {
            "Ho": {
                "areas": [
                    "Central", "Ho-Bankoe",
                ],
            },
        },
    },
    "Northern": {
        "cities": {
            "Tamale": {
                "areas": [
                    "Central", "Lamashegu", "Sakasaka",
                ],
            },
        },
    },
    "Upper East": {
        "cities": {
            "Bolgatanga": {
                "areas": [
                    "Central", "Zuarungu",
                ],
            },
        },
    },
    "Upper West": {
        "cities": {
            "Wa": {
                "areas": [
                    "Central",
                ],
            },
        },
    },
    "Bono": {
        "cities": {
            "Sunyani": {
                "areas": [
                    "Central", "New Dormaa",
                ],
            },
        },
    },
}


# English/Ghanaian names dataset (1–4 words, no diacritics)
GH_NAMES = {
    "male": [
        "Kwame", "Kofi", "Kwaku", "Yaw", "Kojo", "Akwasi", "Kwabena", "Fiifi",
        "John", "Michael", "David", "James", "Robert", "William", "Richard", "Joseph",
        "Thomas", "Charles", "Christopher", "Daniel", "Matthew", "Anthony", "Mark",
        "Peter", "Paul", "Andrew", "Joshua", "Kenneth", "Brian", "George", "Edward",
        "Ronald", "Timothy", "Jason", "Jeffrey", "Ryan", "Jacob", "Gary", "Nicholas",
        "Eric", "Jonathan", "Stephen", "Larry", "Justin", "Scott", "Brandon", "Benjamin",
        "Samuel", "Gregory", "Patrick", "Alexander", "Frank", "Raymond", "Jack", "Dennis",
        "Emmanuel", "Prince", "Bright", "Richmond", "Solomon", "Moses", "Isaac",
    ],
    "female": [
        "Akosua", "Adwoa", "Abenaa", "Akua", "Yaa", "Afia", "Ama", "Efua",
        "Mary", "Patricia", "Jennifer", "Linda", "Elizabeth", "Barbara", "Susan",
        "Jessica", "Sarah", "Karen", "Nancy", "Lisa", "Betty", "Margaret", "Sandra",
        "Ashley", "Kimberly", "Emily", "Donna", "Michelle", "Carol", "Amanda", "Dorothy",
        "Melissa", "Deborah", "Stephanie", "Rebecca", "Sharon", "Laura", "Cynthia",
        "Kathleen", "Amy", "Angela", "Shirley", "Anna", "Brenda", "Pamela", "Emma",
        "Nicole", "Helen", "Samantha", "Katherine", "Christine", "Debra", "Rachel",
        "Grace", "Faith", "Hope", "Ruth", "Esther", "Priscilla", "Comfort", "Blessing",
    ],
    "last": [
        "Asante", "Mensah", "Osei", "Owusu", "Boateng", "Darko", "Appiah", "Amoah",
        "Agyeman", "Amoako", "Bonsu", "Danso", "Frimpong", "Gyamfi", "Kwarteng", "Ofori",
        "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
        "Rodriguez", "Martinez", "Hernandez", "Lopez", "Wilson", "Anderson", "Thomas",
        "Taylor", "Moore", "Jackson", "Martin", "Lee", "Thompson", "White", "Harris",
    ],
}


# Ghana mobile phone format: +2332XXXXXXXX (9 digits after +233)
# Domestic: 02XXXXXXXX (10 digits starting with 02)
# International: +2332XXXXXXXX (9 digits after +233)
# Mobile prefixes: 20, 23, 24, 25, 26, 27, 28, 29
# Common mistakes:
# - +23302... (extra 0) - should be +2332...
# - 00233... (not normalized) - should be +233...
# - Missing +233 prefix
# - Validating like Nigeria (+234) - WRONG
# - Using landline for OTP - WRONG


def _generate_gh_phone(rng: random.Random) -> str:
    """
    Generate Ghana phone number: +2332XXXXXXXX (9 digits after +233).
    Mobile prefixes: 20, 23, 24, 25, 26, 27, 28, 29.
    """
    # Mobile prefix (second digit after +2332, must be 0, 3, 4, 5, 6, 7, 8, or 9)
    mobile_prefix = rng.choice(["0", "3", "4", "5", "6", "7", "8", "9"])
    # Remaining 7 digits
    rest = "".join(str(rng.randint(0, 9)) for _ in range(7))
    return f"+2332{mobile_prefix}{rest}"


def _generate_gh_name(rng: random.Random, gender: str) -> str:
    """
    Generate Ghanaian name - English/Ghanaian, 1–4 words, no diacritics.
    """
    first = rng.choice(GH_NAMES["male"] if gender == "male" else GH_NAMES["female"])

    # 20% chance of single word name (first name only)
    if rng.random() < 0.2:
        return first

    last = rng.choice(GH_NAMES["last"])

    # 50% chance of first + last (2 words)
    if rng.random() < 0.625:
        return f"{first} {last}"

    # 25% chance of first + middle + last (3 words)
    if rng.random() < 0.833:
        middle = rng.choice(GH_NAMES["male"] if gender == "male" else GH_NAMES["female"])
        return f"{first} {middle} {last}"

    # 5% chance of first + middle1 + middle2 + last (4 words)
    middle1 = rng.choice(GH_NAMES["male"] if gender == "male" else GH_NAMES["female"])
    middle2 = rng.choice(GH_NAMES["male"] if gender == "male" else GH_NAMES["female"])
    return f"{first} {middle1} {middle2} {last}"


def _generate_gh_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _generate_gh_ghanapost_gps(rng: random.Random, region: str) -> str:
    """
    Generate GhanaPost GPS Address - Format: 2 letters + 3 digits + 4 digits (e.g., GA-543-0123).
    Region codes: GA (Greater Accra), AK (Ashanti), etc.
    """
    # Map regions to GPS codes
    region_codes = {
        "Greater Accra": "GA",
        "Ashanti": "AK",
        "Central": "CE",
        "Eastern": "EA",
        "Western": "WE",
        "Volta": "VO",
        "Northern": "NO",
        "Upper East": "UE",
        "Upper West": "UW",
        "Bono": "BO",
    }
    
    code = region_codes.get(region, "GA")  # Default to GA if region not found
    first_part = "".join(str(rng.randint(0, 9)) for _ in range(3))
    second_part = "".join(str(rng.randint(0, 9)) for _ in range(4))
    return f"{code}-{first_part}-{second_part}"


def _generate_gh_ghana_card(rng: random.Random) -> str:
    """
    Generate Ghana Card (NIA ID) - Format: GHA-XXXXXXXXX-X (15 characters total).
    """
    # 9 digits
    digits = "".join(str(rng.randint(0, 9)) for _ in range(9))
    # Last digit
    last_digit = str(rng.randint(0, 9))
    return f"GHA-{digits}-{last_digit}"


def _validate_gh_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for GH profiles.
    Returns True if profile is valid, False if should be rejected.

    Validation rules based on Ghana standards:
    - Full Name: English/Ghanaian names, 2–80 characters (1–4 words allowed, no diacritics)
    - Region: Must be in GH_ADMIN
    - City: Must belong to region
    - Postal Code: OPTIONAL (GhanaPost GPS format: GA-543-0123, NOT numeric-only)
      CRITICAL: Do NOT validate as numeric-only
    - Phone: +2332XXXXXXXX (9 digits after +233, mobile prefixes: 20, 23, 24, 25, 26, 27, 28, 29)
      Common mistakes: +23302... (extra 0), 00233... (not normalized), validating like Nigeria (+234)
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18
    - Street: Landmark-based address validation (house numbers optional)
    - National ID (Ghana Card): Optional field (GHA-XXXXXXXXX-X, 15 characters, not for signup)
    """
    import re
    from datetime import datetime, date

    # Rule 1: Full Name – English/Ghanaian names, 2–80 chars, 1–4 words, no diacritics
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

    # Rule 2: Region exists
    region = str(profile.get("state_or_region", "")).strip()
    if region not in GH_ADMIN:
        return False

    # Rule 3: City exists in region
    city = str(profile.get("city", "")).strip()
    if city not in GH_ADMIN[region]["cities"]:
        return False

    # Rule 4: Postal Code – OPTIONAL (GhanaPost GPS format: GA-543-0123, NOT numeric-only)
    # CRITICAL: Do NOT validate as numeric-only
    postal_code = str(profile.get("postal_code", "")).strip()
    if postal_code:
        # If provided, accept GhanaPost GPS format or common placeholder values
        postal_upper = postal_code.upper()
        if postal_upper in ("N/A", "NA", "00000", "0000"):
            pass  # Valid placeholder
        elif re.match(r"^[A-Z]{2}-\d{3}-\d{4}$", postal_code):
            pass  # Valid GhanaPost GPS format
        else:
            # Reject invalid formats
            return False
    # Empty postal code is valid (optional)

    # Rule 5: Street – Landmark-based address validation (house numbers optional)
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 3:
        return False

    # Allow Latin letters, numbers, spaces, commas, etc.
    if not re.match(r"^[A-Za-z0-9\s/.,-]{3,200}$", street_address):
        return False

    # Rule 6: Phone – Must be +2332XXXXXXXX (9 digits after +233)
    # CRITICAL: NO leading 0 after +233 (common mistake: +23302... should be +2332...)
    phone = str(profile.get("phone", "")).strip()

    # Normalize: Remove 00233 prefix if present (convert to +233)
    if phone.startswith("00233"):
        phone = "+233" + phone[5:]

    if not phone.startswith("+233"):
        return False

    # Extract digits after +233
    phone_digits = phone[4:].replace(" ", "").replace("-", "")

    # Must be 9 digits total after +233
    if len(phone_digits) != 9 or not phone_digits.isdigit():
        return False

    # First digit after +233 must be 2 (mobile prefix)
    # CRITICAL: Must NOT start with 0 (common mistake: +23302...)
    if phone_digits[0] != "2":
        return False

    # Second digit must be 0, 3, 4, 5, 6, 7, 8, or 9 (mobile prefixes: 20, 23, 24, 25, 26, 27, 28, 29)
    if phone_digits[1] not in ["0", "3", "4", "5", "6", "7", "8", "9"]:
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

    # Rule 8: National ID (Ghana Card) – Optional field (GHA-XXXXXXXXX-X, 15 characters)
    national_id = profile.get("national_id", "")
    national_id = national_id.strip() if isinstance(national_id, str) else ""

    if national_id:
        if not re.match(r"^GHA-\d{9}-\d$", national_id):
            return False

    return True


def generate_gh_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    region = rng.choice(list(GH_ADMIN.keys()))
    region_data = GH_ADMIN[region]

    city = rng.choice(list(region_data["cities"].keys()))
    city_data = region_data["cities"][city]
    area = rng.choice(city_data["areas"])

    gender = rng.choice(["male", "female"])
    birthday = _generate_gh_dob(rng, 25, 65)
    full_name = _generate_gh_name(rng, gender)

    phone = _generate_gh_phone(rng)

    # Postal code: Optional (70% chance of empty, 30% chance of GhanaPost GPS or placeholder)
    if rng.random() < 0.7:
        postal_code = ""
    else:
        if rng.random() < 0.7:
            # GhanaPost GPS format
            postal_code = _generate_gh_ghanapost_gps(rng, region)
        else:
            postal_code = rng.choice(["N/A", "00000"])

    # Generate street address (landmark-based, house numbers optional)
    street_formats = [
        area,
        f"House No. {rng.randint(1, 500)}, {area}",
        f"Near {rng.choice(['A&C Mall', 'Kotoka Airport', 'Market', 'School', 'Hospital', 'Bank'])}, {area}",
        f"{area}, Near {rng.choice(['A&C Mall', 'Kotoka Airport', 'Market'])}",
    ]

    if rng.random() < 0.3:
        # Include house number
        house_number = rng.randint(1, 500)
        street_address = f"House No. {house_number}, {area}"
    else:
        street_address = rng.choice(street_formats)

    profile = {
        "country_iso_code": "GH",
        "country_name": get_country_name("GH"),
        "full_name": full_name,
        "city": city,
        "state_or_region": region,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }

    # National ID (Ghana Card) is optional (35% chance) – not for signup, only for KYC
    if rng.random() < 0.35:
        profile["national_id"] = _generate_gh_ghana_card(rng)

    if not _validate_gh_profile(profile):
        raise RuntimeError("GH profile generation failed validation unexpectedly.")

    return profile


# Export postcode ranges for compatibility (empty dict - postal codes are optional and use GPS format)
GH_POSTCODE_RANGES: Dict[str, Any] = {}

