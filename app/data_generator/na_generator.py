"""
Namibia (NA) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing regions/cities/suburbs)
- City/Suburb -> postal code (optional/nullable, no standard postal code system)
- Soft street validation (allows suburb + landmark-based address)
- Deterministic via seed (same seed => same output)

NOTE: Namibia is "Southern Africa – phone-centric & suburb-based" market:
- Phone rules are country-specific (+264, 9 digits after +264, mobile prefixes: 081-085)
- Address format is not standardized (suburb-based, landmark-based, house numbers optional)
- Name supports English/Afrikaans/African names, 1–4 words
- Postal code does NOT exist (optional/nullable, users may enter 0000 or PO Box)
- National ID exists but optional (no strict format, not for signup)
"""
import random
from typing import Dict, Any, Optional
from datetime import date, datetime

from .base import get_country_name


# Namibia administrative hierarchy (Region -> City/Town -> Suburb/Area)
# Namibia has NO standard postal code system - postal_code is optional/nullable
NA_ADMIN: Dict[str, Dict[str, Any]] = {
    "Khomas": {
        "cities": {
            "Windhoek": {
                "suburbs": [
                    "Katutura", "Khomasdal", "Eros", "Klein Windhoek", "Ludwigsdorf",
                    "Olympia", "Pionierspark", "Suiderhof", "Wanaheda", "Hochland Park",
                ],
            },
        },
    },
    "Erongo": {
        "cities": {
            "Swakopmund": {
                "suburbs": [
                    "Tamariskia", "Mondesa", "Vineta", "Kramersdorf", "Central",
                ],
            },
            "Walvis Bay": {
                "suburbs": [
                    "Narraville", "Kuisebmond", "Meersig", "Central",
                ],
            },
        },
    },
    "Oshana": {
        "cities": {
            "Oshakati": {
                "suburbs": [
                    "Ondangwa", "Ongwediva", "Central", "Ehenye",
                ],
            },
        },
    },
    "Ohangwena": {
        "cities": {
            "Eenhana": {
                "suburbs": [
                    "Central", "Oshikango",
                ],
            },
        },
    },
    "Otjozondjupa": {
        "cities": {
            "Otjiwarongo": {
                "suburbs": [
                    "Central", "Orwetoveni",
                ],
            },
            "Okahandja": {
                "suburbs": [
                    "Central", "Ombili",
                ],
            },
        },
    },
    "Kavango East": {
        "cities": {
            "Rundu": {
                "suburbs": [
                    "Kehemu", "Tutungeni", "Nkarapamwe", "Central",
                ],
            },
        },
    },
    "Kavango West": {
        "cities": {
            "Nkurenkuru": {
                "suburbs": [
                    "Central",
                ],
            },
        },
    },
    "Hardap": {
        "cities": {
            "Mariental": {
                "suburbs": [
                    "Central", "Tseiblaagte",
                ],
            },
            "Rehoboth": {
                "suburbs": [
                    "Central", "Block A", "Block B",
                ],
            },
        },
    },
    "//Karas": {
        "cities": {
            "Keetmanshoop": {
                "suburbs": [
                    "Central", "Tseiblaagte",
                ],
            },
            "Lüderitz": {
                "suburbs": [
                    "Central", "Nautilus",
                ],
            },
        },
    },
}


# English/Afrikaans/African names dataset (1–4 words, can have middle name)
NA_NAMES = {
    "male": [
        "John", "Michael", "David", "James", "Robert", "William", "Richard", "Joseph",
        "Thomas", "Charles", "Christopher", "Daniel", "Matthew", "Anthony", "Mark",
        "Pieter", "Johan", "Willem", "Andries", "Hendrik", "Stefan", "Gerhard",
        "Petrus", "Jacobus", "Cornelius", "Frederik", "Marthinus",
        "Tobias", "Simon", "Moses", "Johannes", "Petrus", "Andreas",
    ],
    "female": [
        "Mary", "Patricia", "Jennifer", "Linda", "Elizabeth", "Barbara", "Susan",
        "Jessica", "Sarah", "Karen", "Nancy", "Lisa", "Betty", "Margaret", "Sandra",
        "Anna", "Maria", "Johanna", "Susanna", "Magdalena", "Catharina", "Elisabeth",
        "Petronella", "Willemiena", "Cornelia", "Margaretha", "Aletta",
        "Sarah", "Rebecca", "Rachel", "Esther", "Miriam", "Deborah",
    ],
    "last": [
        "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
        "Rodriguez", "Martinez", "Hernandez", "Lopez", "Wilson", "Anderson", "Thomas",
        "Van der Merwe", "Van Wyk", "Botha", "Fourie", "Meyer", "Smit", "De Klerk",
        "Van Niekerk", "Steyn", "Du Plessis", "Venter", "Coetzee", "Nel", "Van Rensburg",
        "Muller", "Kruger", "Van der Berg", "Pretorius", "Swart", "Van Zyl",
    ],
}


# Namibia mobile phone format: +2648XXXXXXXX (9 digits after +264)
# Domestic: 08XXXXXXXX (10 digits starting with 08)
# International: +2648XXXXXXXX (9 digits after +264)
# Mobile prefixes: 081, 082, 083, 084, 085
# Common mistakes:
# - +26408... (extra 0) - should be +2648...
# - 00264... (not normalized) - should be +264...
# - Missing +264 prefix
# - Validate like South Africa (+27) - WRONG


def _generate_na_phone(rng: random.Random) -> str:
    """
    Generate Namibia phone number: +2648XXXXXXXX (9 digits after +264).
    Mobile prefixes: 081, 082, 083, 084, 085.
    """
    # Mobile prefix (second digit after +2648, must be 1-5)
    mobile_prefix = rng.choice(["1", "2", "3", "4", "5"])
    # Remaining 7 digits
    rest = "".join(str(rng.randint(0, 9)) for _ in range(7))
    return f"+2648{mobile_prefix}{rest}"


def _generate_na_name(rng: random.Random, gender: str) -> str:
    """
    Generate English/Afrikaans/African name - 1–4 words, can have middle name.
    """
    first = rng.choice(NA_NAMES["male"] if gender == "male" else NA_NAMES["female"])

    # 20% chance of single word name (first name only)
    if rng.random() < 0.2:
        return first

    last = rng.choice(NA_NAMES["last"])

    # 50% chance of first + last (2 words)
    if rng.random() < 0.625:
        return f"{first} {last}"

    # 25% chance of first + middle + last (3 words)
    if rng.random() < 0.833:
        middle = rng.choice(NA_NAMES["male"] if gender == "male" else NA_NAMES["female"])
        return f"{first} {middle} {last}"

    # 5% chance of first + middle1 + middle2 + last (4 words)
    middle1 = rng.choice(NA_NAMES["male"] if gender == "male" else NA_NAMES["female"])
    middle2 = rng.choice(NA_NAMES["male"] if gender == "male" else NA_NAMES["female"])
    return f"{first} {middle1} {middle2} {last}"


def _generate_na_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _validate_na_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for NA profiles.
    Returns True if profile is valid, False if should be rejected.

    Validation rules based on Namibia standards:
    - Full Name: English/Afrikaans/African names, 2–80 characters (1–4 words allowed)
    - Region: Must be in NA_ADMIN
    - City: Must belong to region
    - Postal Code: OPTIONAL (Namibia has NO standard postal code system)
      Accept: "", "0000", "N/A", "NA", or PO Box format
    - Phone: +2648XXXXXXXX (9 digits after +264, mobile prefixes: 081-085)
      Common mistakes: +26408... (extra 0), 00264... (not normalized), missing +264
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18
    - Street: Soft validation, allows suburb + landmark-based address
    - National ID: Optional field (no strict format, not for signup)
    """
    import re
    from datetime import datetime, date

    # Rule 1: Full Name – English/Afrikaans/African names, 2–80 chars, 1–4 words
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 80:
        return False

    # Allow Latin letters, spaces, apostrophes, hyphens
    if not re.match(r"^[A-Za-z\s'-]{2,80}$", full_name):
        return False

    # Must have 1-4 words
    words = full_name.split()
    if len(words) < 1 or len(words) > 4:
        return False

    # Rule 2: Region exists
    region = str(profile.get("state_or_region", "")).strip()
    if region not in NA_ADMIN:
        return False

    # Rule 3: City exists in region
    city = str(profile.get("city", "")).strip()
    if city not in NA_ADMIN[region]["cities"]:
        return False

    # Rule 4: Postal Code – OPTIONAL (Namibia has NO standard postal code)
    # Accept: "", "0000", "N/A", "NA", or PO Box format (PO Box 1234)
    postal_code = str(profile.get("postal_code", "")).strip()
    if postal_code:
        # If provided, accept common placeholder values or PO Box format
        postal_upper = postal_code.upper()
        if postal_upper in ("N/A", "NA", "0000", "00000"):
            pass  # Valid placeholder
        elif re.match(r"^PO\s*BOX\s*\d+$", postal_upper):
            pass  # Valid PO Box format
        elif len(postal_code) in (4, 5) and postal_code.isdigit():
            pass  # Accept 4-5 digit placeholder
        else:
            # Reject invalid formats
            return False
    # Empty postal code is valid (optional)

    # Rule 5: Street – Soft validation (allows suburb + landmark-based address)
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 3:
        return False

    # Allow Latin letters, numbers, spaces, commas, etc.
    if not re.match(r"^[A-Za-z0-9\s/.,-]{3,200}$", street_address):
        return False

    # Rule 6: Phone – Must be +2648XXXXXXXX (9 digits after +264)
    # CRITICAL: NO leading 0 after +264 (common mistake: +26408... should be +2648...)
    phone = str(profile.get("phone", "")).strip()

    # Normalize: Remove 00264 prefix if present (convert to +264)
    if phone.startswith("00264"):
        phone = "+264" + phone[5:]

    if not phone.startswith("+264"):
        return False

    # Extract digits after +264
    phone_digits = phone[4:].replace(" ", "").replace("-", "")

    # Must be 9 digits total after +264
    if len(phone_digits) != 9 or not phone_digits.isdigit():
        return False

    # First digit after +264 must be 8 (mobile prefix)
    # CRITICAL: Must NOT start with 0 (common mistake: +26408...)
    if phone_digits[0] != "8":
        return False

    # Second digit must be 1-5 (mobile prefixes: 081, 082, 083, 084, 085)
    if phone_digits[1] not in ["1", "2", "3", "4", "5"]:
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

    # Rule 8: National ID – Optional field (no strict format)
    national_id = profile.get("national_id", "")
    national_id = national_id.strip() if isinstance(national_id, str) else ""

    if national_id:
        # Basic length check (reasonable range), but no strict format validation
        if len(national_id) < 5 or len(national_id) > 20:
            return False

    return True


def generate_na_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    region = rng.choice(list(NA_ADMIN.keys()))
    region_data = NA_ADMIN[region]

    city = rng.choice(list(region_data["cities"].keys()))
    city_data = region_data["cities"][city]
    suburb = rng.choice(city_data["suburbs"])

    gender = rng.choice(["male", "female"])
    birthday = _generate_na_dob(rng, 25, 65)
    full_name = _generate_na_name(rng, gender)

    phone = _generate_na_phone(rng)

    # Postal code: Optional (80% chance of empty, 20% chance of placeholder or PO Box)
    if rng.random() < 0.8:
        postal_code = ""
    else:
        if rng.random() < 0.5:
            postal_code = rng.choice(["0000", "N/A"])
        else:
            # PO Box format
            box_number = rng.randint(1000, 9999)
            postal_code = f"PO Box {box_number}"

    # Generate street address (suburb-based, landmark-based, house numbers optional)
    street_formats = [
        suburb,
        f"{rng.randint(1, 500)} {rng.choice(['Independence Avenue', 'Sam Nujoma Drive', 'Robert Mugabe Avenue', 'Fidel Castro Street'])}",
        f"Near {rng.choice(['Shopping Centre', 'Mall', 'Hospital', 'School', 'Market'])}",
        f"{suburb}, {rng.choice(['Near Shopping Centre', 'Near Hospital', 'Near School'])}",
    ]

    if rng.random() < 0.4:
        # Include house number
        house_number = rng.randint(1, 500)
        street_address = f"{house_number} {rng.choice(['Independence Avenue', 'Sam Nujoma Drive', 'Robert Mugabe Avenue'])}"
    else:
        street_address = rng.choice(street_formats)

    profile = {
        "country_iso_code": "NA",
        "country_name": get_country_name("NA"),
        "full_name": full_name,
        "city": city,
        "state_or_region": region,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }

    # National ID is optional (30% chance) – not for signup, only for KYC
    if rng.random() < 0.3:
        # Generate a placeholder ID (no standard format, just reasonable length)
        id_length = rng.choice([8, 9, 10, 11, 12])
        national_id = "".join(str(rng.randint(0, 9)) for _ in range(id_length))
        profile["national_id"] = national_id

    if not _validate_na_profile(profile):
        raise RuntimeError("NA profile generation failed validation unexpectedly.")

    return profile


# Export postcode ranges for compatibility (empty dict - postal codes are optional and not standardized)
NA_POSTCODE_RANGES: Dict[str, Any] = {}

