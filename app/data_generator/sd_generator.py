"""
Sudan (SD) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing states/cities/areas)
- State -> City -> postal code (optional/nullable, no standard postal code system)
- Landmark-based address validation (no house numbers/streets)
- Deterministic via seed (same seed => same output)

NOTE: Sudan is "fragile & extreme edge-case" market:
- Phone rules are CRITICAL (+249, 9 digits after +249, mobile prefixes: 90, 91, 92, 93, 95)
- Address format is not standardized (landmark-based, no house numbers/streets)
- Name supports Arabic script + Latin transliteration, 1–5 words (name + father + grandfather + tribe)
- Postal code does NOT exist (optional/nullable, users may enter 00000 or N/A)
- National ID exists but not standardized (optional, treat as free-text/file, not for signup)
"""
import random
from typing import Dict, Any, Optional
from datetime import date, datetime

from .base import get_country_name


# Sudan administrative hierarchy (State -> City/Locality -> Area/Neighborhood)
# Sudan has NO standard postal code system - postal_code is optional/nullable
SD_ADMIN: Dict[str, Dict[str, Any]] = {
    "Khartoum": {
        "cities": {
            "Khartoum": {
                "areas": [
                    "Al-Mogran", "Al-Riyadh", "Al-Amarat", "Al-Sahafa", "Al-Manshiya",
                    "Al-Daim", "Al-Kalakla", "Al-Jerif", "Al-Salama", "Al-Mamoura",
                ],
            },
            "Omdurman": {
                "areas": [
                    "Al-Thawra", "Al-Haj Yousif", "Al-Souq Al-Shaabi", "Al-Morada",
                ],
            },
            "Khartoum North": {
                "areas": [
                    "Al-Kadro", "Al-Haj Yousif", "Al-Shajara",
                ],
            },
        },
    },
    "Gezira": {
        "cities": {
            "Wad Medani": {
                "areas": [
                    "Al-Markaz", "Al-Souq", "Al-Hilla Al-Jadida",
                ],
            },
        },
    },
    "Red Sea": {
        "cities": {
            "Port Sudan": {
                "areas": [
                    "Al-Markaz", "Al-Souq", "Al-Salala",
                ],
            },
        },
    },
    "Kassala": {
        "cities": {
            "Kassala": {
                "areas": [
                    "Al-Markaz", "Al-Souq", "Al-Khatmiya",
                ],
            },
        },
    },
    "North Darfur": {
        "cities": {
            "El Fasher": {
                "areas": [
                    "Al-Markaz", "Al-Souq",
                ],
            },
        },
    },
    "South Darfur": {
        "cities": {
            "Nyala": {
                "areas": [
                    "Al-Markaz", "Al-Souq",
                ],
            },
        },
    },
    "White Nile": {
        "cities": {
            "Kosti": {
                "areas": [
                    "Al-Markaz", "Al-Souq",
                ],
            },
        },
    },
    "Blue Nile": {
        "cities": {
            "Ed Damazin": {
                "areas": [
                    "Al-Markaz", "Al-Souq",
                ],
            },
        },
    },
}


# Arabic + Latin names dataset (1–5 words, name + father + grandfather + tribe)
SD_NAMES = {
    "male": [
        # Latin transliterations
        "Mohammed", "Ahmed", "Ali", "Hassan", "Hussein", "Omar", "Yusuf", "Ibrahim",
        "Hamid", "Karim", "Rashid", "Nasir", "Farid", "Sami", "Tariq", "Zahir",
        "Bashir", "Jamil", "Nadir", "Wali", "Salih", "Mahmoud", "Abdullah", "Osman",
        "Khalil", "Saeed", "Mansour", "Nasser", "Faisal", "Yasin", "Zain", "Amir",
        # Arabic names
        "محمد", "أحمد", "علي", "حسن", "حسين", "عمر", "يوسف", "إبراهيم",
        "حامد", "كريم", "راشد", "ناصر", "فريد", "سامي", "طارق", "ظاهر",
    ],
    "female": [
        # Latin transliterations
        "Fatima", "Aisha", "Khadija", "Mariam", "Zainab", "Amina", "Sara", "Layla",
        "Noor", "Hiba", "Rania", "Dina", "Yasmin", "Nadia", "Samira", "Leila",
        "Salma", "Nour", "Hanan", "Mona", "Rana", "Dalia", "Lina", "Rima",
        # Arabic names
        "فاطمة", "عائشة", "خديجة", "مريم", "زينب", "أمينة", "سارة", "ليلى",
        "نور", "هبة", "رانيا", "دينا", "ياسمين", "نادية", "سميرة",
    ],
    "father": [
        "Mohammed", "Ahmed", "Ali", "Hassan", "Hussein", "Omar", "Yusuf", "Ibrahim",
        "Hamid", "Karim", "Rashid", "Nasir", "Farid", "Sami", "Tariq",
        "محمد", "أحمد", "علي", "حسن", "حسين", "عمر",
    ],
    "grandfather": [
        "Mohammed", "Ahmed", "Ali", "Hassan", "Hussein", "Omar", "Yusuf",
        "محمد", "أحمد", "علي", "حسن", "حسين",
    ],
    "tribe": [
        "Al-Mahdi", "Al-Abbasi", "Al-Hashimi", "Al-Qurayshi", "Al-Ansari",
        "Al-Baghdadi", "Al-Khartoumi", "Al-Omdurmani", "Al-Gezira", "Al-Darfuri",
        "المهدي", "العباسي", "الهاشمي", "القريشي", "الأنصاري",
    ],
}


# Sudan mobile phone format: +2499XXXXXXXX (9 digits after +249)
# Domestic: 09XXXXXXXX (10 digits starting with 09)
# International: +2499XXXXXXXX (9 digits after +249)
# Mobile prefixes: 90, 91, 92, 93, 95
# Common mistakes:
# - +24909... (extra 0) - should be +2499...
# - 00249... (not normalized) - should be +249...
# - Missing +249 prefix
# - Using landline for OTP - WRONG


def _generate_sd_phone(rng: random.Random) -> str:
    """
    Generate Sudan phone number: +2499XXXXXXXX (9 digits after +249).
    Mobile prefixes: 90, 91, 92, 93, 95.
    """
    # Mobile prefix (second digit after +2499, must be 0, 1, 2, 3, or 5)
    mobile_prefix = rng.choice(["0", "1", "2", "3", "5"])
    # Remaining 7 digits
    rest = "".join(str(rng.randint(0, 9)) for _ in range(7))
    return f"+2499{mobile_prefix}{rest}"


def _generate_sd_name(rng: random.Random, gender: str) -> str:
    """
    Generate Sudanese name - Arabic + Latin, 1–5 words (name + father + grandfather + tribe).
    """
    first = rng.choice(SD_NAMES["male"] if gender == "male" else SD_NAMES["female"])

    # 15% chance of single word name (first name only)
    if rng.random() < 0.15:
        return first

    # 25% chance of first + father (2 words)
    if rng.random() < 0.357:
        father = rng.choice(SD_NAMES["father"])
        return f"{first} {father}"

    # 30% chance of first + father + grandfather (3 words)
    if rng.random() < 0.625:
        father = rng.choice(SD_NAMES["father"])
        grandfather = rng.choice(SD_NAMES["grandfather"])
        return f"{first} {father} {grandfather}"

    # 20% chance of first + father + grandfather + tribe (4 words)
    if rng.random() < 0.833:
        father = rng.choice(SD_NAMES["father"])
        grandfather = rng.choice(SD_NAMES["grandfather"])
        tribe = rng.choice(SD_NAMES["tribe"])
        return f"{first} {father} {grandfather} {tribe}"

    # 10% chance of first + father + grandfather + tribe + additional (5 words)
    father = rng.choice(SD_NAMES["father"])
    grandfather = rng.choice(SD_NAMES["grandfather"])
    tribe = rng.choice(SD_NAMES["tribe"])
    additional = rng.choice(SD_NAMES["father"])
    return f"{first} {father} {grandfather} {tribe} {additional}"


def _generate_sd_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _validate_sd_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for SD profiles.
    Returns True if profile is valid, False if should be rejected.

    Validation rules based on Sudan standards:
    - Full Name: Arabic script + Latin transliteration, 1–120 characters (1–5 words allowed)
    - State: Must be in SD_ADMIN
    - City: Must belong to state
    - Postal Code: OPTIONAL (Sudan has NO standard postal code system)
      Accept: "", "00000", "N/A", "NA"
    - Phone: +2499XXXXXXXX (9 digits after +249, mobile prefixes: 90, 91, 92, 93, 95)
      Common mistakes: +24909... (extra 0), 00249... (not normalized), missing +249
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18
    - Street: Landmark-based address validation (no house numbers/streets required)
    - National ID: Optional field (not standardized, treat as free-text/file, not for signup)
    """
    import re
    from datetime import datetime, date

    # Rule 1: Full Name – Arabic script + Latin, 1–120 chars, 1–5 words
    # CRITICAL: Do NOT require last name or assume Western name structure
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 1 or len(full_name) > 120:
        return False

    # Allow Latin letters + Arabic script (Unicode \u0600-\u06FF) + spaces + hyphens
    if not re.match(r"^[A-Za-z\u0600-\u06FF\s-]{1,120}$", full_name):
        return False

    # Must have 1-5 words
    words = full_name.split()
    if len(words) < 1 or len(words) > 5:
        return False

    # Rule 2: State exists
    state = str(profile.get("state_or_region", "")).strip()
    if state not in SD_ADMIN:
        return False

    # Rule 3: City exists in state
    city = str(profile.get("city", "")).strip()
    if city not in SD_ADMIN[state]["cities"]:
        return False

    # Rule 4: Postal Code – OPTIONAL (Sudan has NO standard postal code)
    # Accept: "", "00000", "N/A", "NA"
    postal_code = str(profile.get("postal_code", "")).strip()
    if postal_code:
        # If provided, accept common placeholder values
        postal_upper = postal_code.upper()
        if postal_upper in ("N/A", "NA", "00000", "0000"):
            pass  # Valid placeholder
        elif len(postal_code) in (4, 5) and postal_code.isdigit():
            pass  # Accept 4-5 digit placeholder
        else:
            # Reject invalid formats
            return False
    # Empty postal code is valid (optional)

    # Rule 5: Street – Landmark-based address validation (no house numbers/streets required)
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 3:
        return False

    # Allow Latin, Arabic script, numbers, spaces, commas, etc.
    if not re.match(r"^[A-Za-z\u0600-\u06FF0-9\s/.,-]{3,200}$", street_address):
        return False

    # Rule 6: Phone – Must be +2499XXXXXXXX (9 digits after +249)
    # CRITICAL: NO leading 0 after +249 (common mistake: +24909... should be +2499...)
    phone = str(profile.get("phone", "")).strip()

    # Normalize: Remove 00249 prefix if present (convert to +249)
    if phone.startswith("00249"):
        phone = "+249" + phone[5:]

    if not phone.startswith("+249"):
        return False

    # Extract digits after +249
    phone_digits = phone[4:].replace(" ", "").replace("-", "")

    # Must be 9 digits total after +249
    if len(phone_digits) != 9 or not phone_digits.isdigit():
        return False

    # First digit after +249 must be 9 (mobile prefix)
    # CRITICAL: Must NOT start with 0 (common mistake: +24909...)
    if phone_digits[0] != "9":
        return False

    # Second digit must be 0, 1, 2, 3, or 5 (mobile prefixes: 90, 91, 92, 93, 95)
    if phone_digits[1] not in ["0", "1", "2", "3", "5"]:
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

    # Rule 8: National ID – Optional field (not standardized, treat as free-text/file)
    # No validation for national_id - it's optional and not standardized

    return True


def generate_sd_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    state = rng.choice(list(SD_ADMIN.keys()))
    state_data = SD_ADMIN[state]

    city = rng.choice(list(state_data["cities"].keys()))
    city_data = state_data["cities"][city]
    area = rng.choice(city_data["areas"])

    gender = rng.choice(["male", "female"])
    birthday = _generate_sd_dob(rng, 25, 65)
    full_name = _generate_sd_name(rng, gender)

    phone = _generate_sd_phone(rng)

    # Postal code: Optional (85% chance of empty, 15% chance of placeholder)
    if rng.random() < 0.85:
        postal_code = ""
    else:
        postal_code = rng.choice(["00000", "N/A"])

    # Generate street address (landmark-based, no house numbers/streets)
    street_formats = [
        area,
        f"Near {rng.choice(['Souq Al-Arabi', 'Market', 'Mosque', 'School', 'Hospital', 'Bank'])}, {area}",
        f"{area}, Near {rng.choice(['Souq Al-Arabi', 'Market', 'Mosque'])}",
        # Arabic addresses
        f"قرب {rng.choice(['السوق العربي', 'السوق', 'المسجد', 'المدرسة'])}, {area}",
    ]

    street_address = rng.choice(street_formats)

    profile = {
        "country_iso_code": "SD",
        "country_name": get_country_name("SD"),
        "full_name": full_name,
        "city": city,
        "state_or_region": state,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }

    # National ID is optional (20% chance) – not standardized, treat as free-text/file
    if rng.random() < 0.2:
        # Generate a placeholder ID (no standard format)
        national_id = "".join(str(rng.randint(0, 9)) for _ in range(rng.randint(8, 15)))
        profile["national_id"] = national_id

    if not _validate_sd_profile(profile):
        raise RuntimeError("SD profile generation failed validation unexpectedly.")

    return profile


# Export postcode ranges for compatibility (empty dict - postal codes are optional and not standardized)
SD_POSTCODE_RANGES: Dict[str, Any] = {}

