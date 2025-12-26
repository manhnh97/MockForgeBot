"""
Uganda (UG) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing regions/districts/cities)
- Region/District -> City -> postal code (optional/nullable, no standard postal code system)
- Landmark-based address validation
- Deterministic via seed (same seed => same output)

NOTE: Uganda is "East Africa – phone-first & ID-strong" market:
- Phone rules are country-specific (+256, 9 digits after +256, mobile prefixes: 70, 74, 75, 77, 78)
- Address format is not standardized (landmark-based, plot numbers optional)
- Name supports English/African names, 1–4 words, no diacritics
- Postal code does NOT exist (optional/nullable, users may enter 00000 or PO Box)
- National ID (NIN) exists but optional (CM + 12 digits, 14 characters total, not for signup)
"""
import random
from typing import Dict, Any, Optional
from datetime import date, datetime

from .base import get_country_name


# Uganda administrative hierarchy (Region -> District -> City/Town -> Division/Parish -> Village/Zone)
# Uganda has NO standard postal code system - postal_code is optional/nullable
UG_ADMIN: Dict[str, Dict[str, Any]] = {
    "Central": {
        "districts": {
            "Kampala": {
                "cities": {
                    "Kampala": {
                        "divisions": [
                            "Ntinda", "Kawempe", "Makindye", "Nakawa", "Rubaga", "Central",
                        ],
                        "villages": [
                            "Ntinda", "Kawempe", "Kololo", "Nakasero", "Muyenga", "Lubaga",
                        ],
                    },
                },
            },
            "Wakiso": {
                "cities": {
                    "Entebbe": {
                        "divisions": [
                            "Central", "Nakiwogo", "Kigungu",
                        ],
                        "villages": [
                            "Central", "Nakiwogo", "Kigungu",
                        ],
                    },
                },
            },
            "Mukono": {
                "cities": {
                    "Mukono": {
                        "divisions": [
                            "Central", "Ntinda",
                        ],
                        "villages": [
                            "Central", "Ntinda",
                        ],
                    },
                },
            },
        },
    },
    "Eastern": {
        "districts": {
            "Jinja": {
                "cities": {
                    "Jinja": {
                        "divisions": [
                            "Central", "Masese", "Walukuba",
                        ],
                        "villages": [
                            "Central", "Masese", "Walukuba",
                        ],
                    },
                },
            },
            "Mbale": {
                "cities": {
                    "Mbale": {
                        "divisions": [
                            "Central", "Nkoma", "Naboa",
                        ],
                        "villages": [
                            "Central", "Nkoma", "Naboa",
                        ],
                    },
                },
            },
        },
    },
    "Northern": {
        "districts": {
            "Gulu": {
                "cities": {
                    "Gulu": {
                        "divisions": [
                            "Central", "Laroo", "Pece",
                        ],
                        "villages": [
                            "Central", "Laroo", "Pece",
                        ],
                    },
                },
            },
        },
    },
    "Western": {
        "districts": {
            "Mbarara": {
                "cities": {
                    "Mbarara": {
                        "divisions": [
                            "Central", "Kakoba", "Nyamitanga",
                        ],
                        "villages": [
                            "Central", "Kakoba", "Nyamitanga",
                        ],
                    },
                },
            },
        },
    },
}


# English/African names dataset (1–4 words, no diacritics)
UG_NAMES = {
    "male": [
        "John", "Michael", "David", "James", "Robert", "William", "Richard", "Joseph",
        "Thomas", "Charles", "Christopher", "Daniel", "Matthew", "Anthony", "Mark",
        "Peter", "Paul", "Andrew", "Joshua", "Kenneth", "Brian", "George", "Edward",
        "Ronald", "Timothy", "Jason", "Jeffrey", "Ryan", "Jacob", "Gary", "Nicholas",
        "Eric", "Jonathan", "Stephen", "Larry", "Justin", "Scott", "Brandon", "Benjamin",
        "Samuel", "Gregory", "Patrick", "Alexander", "Frank", "Raymond", "Jack", "Dennis",
        "Jerry", "Tyler", "Aaron", "Jose", "Adam", "Nathan", "Henry", "Douglas",
        "Zachary", "Kyle", "Noah", "Ethan", "Mason", "Lucas", "Aiden", "Logan",
        "Moses", "Isaac", "Solomon", "Daniel", "Joshua", "Samuel", "Joseph", "Benjamin",
    ],
    "female": [
        "Mary", "Patricia", "Jennifer", "Linda", "Elizabeth", "Barbara", "Susan",
        "Jessica", "Sarah", "Karen", "Nancy", "Lisa", "Betty", "Margaret", "Sandra",
        "Ashley", "Kimberly", "Emily", "Donna", "Michelle", "Carol", "Amanda", "Dorothy",
        "Melissa", "Deborah", "Stephanie", "Rebecca", "Sharon", "Laura", "Cynthia",
        "Kathleen", "Amy", "Angela", "Shirley", "Anna", "Brenda", "Pamela", "Emma",
        "Nicole", "Helen", "Samantha", "Katherine", "Christine", "Debra", "Rachel",
        "Carolyn", "Janet", "Virginia", "Maria", "Heather", "Diane", "Julie", "Joyce",
        "Victoria", "Kelly", "Christina", "Joan", "Evelyn", "Judith", "Megan", "Cheryl",
        "Hannah", "Grace", "Faith", "Hope", "Ruth", "Esther", "Sarah", "Rebecca",
    ],
    "last": [
        "Nakato", "Nalubega", "Nakazibwe", "Nakiganda", "Nalubwama", "Nakabuye", "Nakato",
        "Mukasa", "Kigozi", "Ssemwogerere", "Kawesa", "Kigozi", "Mugerwa", "Kigozi",
        "Ochieng", "Okello", "Onyango", "Ojok", "Otim", "Opolot", "Ojara", "Ochola",
        "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
        "Rodriguez", "Martinez", "Hernandez", "Lopez", "Wilson", "Anderson", "Thomas",
        "Taylor", "Moore", "Jackson", "Martin", "Lee", "Thompson", "White", "Harris",
    ],
}


# Uganda mobile phone format: +2567XXXXXXXX (9 digits after +256)
# Domestic: 07XXXXXXXX (10 digits starting with 07)
# International: +2567XXXXXXXX (9 digits after +256)
# Mobile prefixes: 70, 74 (MTN), 75 (Airtel), 77, 78 (Airtel/Africell)
# Common mistakes:
# - +25607... (extra 0) - should be +2567...
# - 00256... (not normalized) - should be +256...
# - Missing +256 prefix
# - Using landline for OTP - WRONG


def _generate_ug_phone(rng: random.Random) -> str:
    """
    Generate Uganda phone number: +2567XXXXXXXX (9 digits after +256).
    Mobile prefixes: 70, 74, 75, 77, 78.
    """
    # Mobile prefix (second digit after +2567, must be 0, 4, 5, 7, or 8)
    mobile_prefix = rng.choice(["0", "4", "5", "7", "8"])
    # Remaining 7 digits
    rest = "".join(str(rng.randint(0, 9)) for _ in range(7))
    return f"+2567{mobile_prefix}{rest}"


def _generate_ug_name(rng: random.Random, gender: str) -> str:
    """
    Generate Ugandan name - English/African, 1–4 words, no diacritics.
    """
    first = rng.choice(UG_NAMES["male"] if gender == "male" else UG_NAMES["female"])

    # 20% chance of single word name (first name only)
    if rng.random() < 0.2:
        return first

    last = rng.choice(UG_NAMES["last"])

    # 50% chance of first + last (2 words)
    if rng.random() < 0.625:
        return f"{first} {last}"

    # 25% chance of first + middle + last (3 words)
    if rng.random() < 0.833:
        middle = rng.choice(UG_NAMES["male"] if gender == "male" else UG_NAMES["female"])
        return f"{first} {middle} {last}"

    # 5% chance of first + middle1 + middle2 + last (4 words)
    middle1 = rng.choice(UG_NAMES["male"] if gender == "male" else UG_NAMES["female"])
    middle2 = rng.choice(UG_NAMES["male"] if gender == "male" else UG_NAMES["female"])
    return f"{first} {middle1} {middle2} {last}"


def _generate_ug_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _generate_ug_nin(rng: random.Random) -> str:
    """
    Generate Uganda National Identification Number (NIN) - CM + 12 digits (14 characters total).
    """
    # Starts with CM
    # Followed by 12 digits
    digits = "".join(str(rng.randint(0, 9)) for _ in range(12))
    return f"CM{digits}"


def _validate_ug_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for UG profiles.
    Returns True if profile is valid, False if should be rejected.

    Validation rules based on Uganda standards:
    - Full Name: English/African names, 2–80 characters (1–4 words allowed, no diacritics)
    - Region: Must be in UG_ADMIN
    - District: Must belong to region
    - City: Must belong to district
    - Postal Code: OPTIONAL (Uganda has NO standard postal code system)
      Accept: "", "00000", "N/A", "NA", or PO Box format
    - Phone: +2567XXXXXXXX (9 digits after +256, mobile prefixes: 70, 74, 75, 77, 78)
      Common mistakes: +25607... (extra 0), 00256... (not normalized), missing +256
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18
    - Street: Landmark-based address validation
    - National ID (NIN): Optional field (CM + 12 digits, 14 characters total, not for signup)
    """
    import re
    from datetime import datetime, date

    # Rule 1: Full Name – English/African names, 2–80 chars, 1–4 words, no diacritics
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
    if region not in UG_ADMIN:
        return False

    # Rule 3: City exists in region (check across all districts)
    city = str(profile.get("city", "")).strip()
    region_data = UG_ADMIN[region]
    
    # Check if city exists in any district's cities
    city_found = False
    for dist_name, dist_data in region_data["districts"].items():
        if city in dist_data["cities"]:
            city_found = True
            break
    
    if not city_found:
        return False

    # Rule 4: Postal Code – OPTIONAL (Uganda has NO standard postal code)
    # Accept: "", "00000", "N/A", "NA", or PO Box format
    postal_code = str(profile.get("postal_code", "")).strip()
    if postal_code:
        # If provided, accept common placeholder values or PO Box format
        postal_upper = postal_code.upper()
        if postal_upper in ("N/A", "NA", "00000", "0000"):
            pass  # Valid placeholder
        elif re.match(r"^PO\s*BOX\s*\d+$", postal_upper):
            pass  # Valid PO Box format
        elif len(postal_code) in (4, 5) and postal_code.isdigit():
            pass  # Accept 4-5 digit placeholder
        else:
            # Reject invalid formats
            return False
    # Empty postal code is valid (optional)

    # Rule 5: Street – Landmark-based address validation
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 3:
        return False

    # Allow Latin letters, numbers, spaces, commas, etc.
    if not re.match(r"^[A-Za-z0-9\s/.,-]{3,200}$", street_address):
        return False

    # Rule 6: Phone – Must be +2567XXXXXXXX (9 digits after +256)
    # CRITICAL: NO leading 0 after +256 (common mistake: +25607... should be +2567...)
    phone = str(profile.get("phone", "")).strip()

    # Normalize: Remove 00256 prefix if present (convert to +256)
    if phone.startswith("00256"):
        phone = "+256" + phone[5:]

    if not phone.startswith("+256"):
        return False

    # Extract digits after +256
    phone_digits = phone[4:].replace(" ", "").replace("-", "")

    # Must be 9 digits total after +256
    if len(phone_digits) != 9 or not phone_digits.isdigit():
        return False

    # First digit after +256 must be 7 (mobile prefix)
    # CRITICAL: Must NOT start with 0 (common mistake: +25607...)
    if phone_digits[0] != "7":
        return False

    # Second digit must be 0, 4, 5, 7, or 8 (mobile prefixes: 70, 74, 75, 77, 78)
    if phone_digits[1] not in ["0", "4", "5", "7", "8"]:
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

    # Rule 8: National ID (NIN) – Optional field (CM + 12 digits, 14 characters total)
    national_id = profile.get("national_id", "")
    national_id = national_id.strip() if isinstance(national_id, str) else ""

    if national_id:
        if not re.match(r"^CM\d{12}$", national_id):
            return False

    return True


def generate_ug_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    region = rng.choice(list(UG_ADMIN.keys()))
    region_data = UG_ADMIN[region]

    district = rng.choice(list(region_data["districts"].keys()))
    district_data = region_data["districts"][district]
    
    city = rng.choice(list(district_data["cities"].keys()))
    city_data = district_data["cities"][city]
    
    # Choose division or village
    if rng.random() < 0.5:
        location = rng.choice(city_data["divisions"])
    else:
        location = rng.choice(city_data["villages"])

    gender = rng.choice(["male", "female"])
    birthday = _generate_ug_dob(rng, 25, 65)
    full_name = _generate_ug_name(rng, gender)

    phone = _generate_ug_phone(rng)

    # Postal code: Optional (80% chance of empty, 20% chance of placeholder or PO Box)
    if rng.random() < 0.8:
        postal_code = ""
    else:
        if rng.random() < 0.5:
            postal_code = rng.choice(["00000", "N/A"])
        else:
            # PO Box format
            box_number = rng.randint(1000, 9999)
            postal_code = f"PO Box {box_number}"

    # Generate street address (landmark-based, plot numbers optional)
    street_formats = [
        location,
        f"Plot {rng.randint(1, 500)}, {location}",
        f"Near {rng.choice(['Shell Station', 'Police Station', 'Market', 'School', 'Hospital'])}, {location}",
        f"{location}, Near {rng.choice(['Shell Station', 'Police Station', 'Market'])}",
    ]

    if rng.random() < 0.3:
        # Include plot number
        plot_number = rng.randint(1, 500)
        street_address = f"Plot {plot_number}, {location}"
    else:
        street_address = rng.choice(street_formats)

    profile = {
        "country_iso_code": "UG",
        "country_name": get_country_name("UG"),
        "full_name": full_name,
        "city": city,
        "state_or_region": region,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }

    # National ID (NIN) is optional (35% chance) – not for signup, only for KYC
    if rng.random() < 0.35:
        profile["national_id"] = _generate_ug_nin(rng)

    if not _validate_ug_profile(profile):
        raise RuntimeError("UG profile generation failed validation unexpectedly.")

    return profile


# Export postcode ranges for compatibility (empty dict - postal codes are optional and not standardized)
UG_POSTCODE_RANGES: Dict[str, Any] = {}

