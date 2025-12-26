"""
Lebanon (LB) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing governorates/cities/streets)
- City/Street -> postal code (Lebanon has NO standard postal code - optional)
- Soft street validation (allows landmark-based address)
- Deterministic via seed (same seed => same output)

NOTE: Lebanon is "address-light, phone-heavy" market:
- Phone rules are country-specific (+961, mobile prefixes 3 or 7[1-9], no leading 0 after +961)
- Address format is not standardized (landmark-based, house numbers not common)
- Name supports both Latin and Arabic script (Arabic/French/English)
- Postal code does NOT exist (optional/nullable)
- National ID is not standardized (optional, no hard validation)
"""
import random
from typing import Dict, Any, Optional
from datetime import date

from .base import get_country_name


# Lebanon administrative hierarchy (Governorate -> District -> City/Area)
# Lebanon has NO standard postal code system - postal_code is optional
LB_ADMIN: Dict[str, Dict[str, Any]] = {
    "Beirut": {
        "cities": {
            "Beirut": {
                "Hamra": None,
                "Achrafieh": None,
                "Downtown": None,
                "Verdun": None,
            },
        },
    },
    "Mount Lebanon": {
        "cities": {
            "Jounieh": {
                "City Center": None,
                "Kaslik": None,
            },
            "Baabda": {
                "City Center": None,
            },
        },
    },
    "North Lebanon": {
        "cities": {
            "Tripoli": {
                "Old City": None,
                "City Center": None,
            },
        },
    },
    "Akkar": {
        "cities": {
            "Halba": {
                "City Center": None,
            },
        },
    },
    "Bekaa": {
        "cities": {
            "Zahle": {
                "City Center": None,
            },
        },
    },
    "Baalbek-Hermel": {
        "cities": {
            "Baalbek": {
                "City Center": None,
            },
        },
    },
    "South Lebanon": {
        "cities": {
            "Sidon": {
                "City Center": None,
            },
        },
    },
    "Nabatieh": {
        "cities": {
            "Nabatieh": {
                "City Center": None,
            },
        },
    },
}

# Lebanese names dataset (very flexible: 1-4 words, supports Latin and Arabic script)
# Common Lebanese names (Latin transliteration)
LB_NAMES = {
    "male": [
        "Mohammed", "Ahmed", "Ali", "Hassan", "Hussain", "Omar", "Yusuf", "Ibrahim", "Hamid", "Karim",
        "Rashid", "Nasir", "Farid", "Sami", "Tariq", "Zahir", "Bashir", "Jamil", "Nadir", "Wali",
        "Joseph", "Pierre", "Antoine", "Georges", "Michel", "Jean", "Marc", "Paul", "Charles", "Henri",
    ],
    "female": [
        "Fatima", "Ayesha", "Zainab", "Maryam", "Aisha", "Hafsa", "Khadija", "Sana", "Amina", "Zara",
        "Hania", "Mariam", "Aiza", "Hoorain", "Eshaal", "Zunaira", "Hareem", "Anaya", "Zoya", "Hira",
        "Marie", "Sophie", "Nathalie", "Catherine", "Isabelle", "Claire", "Julie", "Sarah", "Emma", "Léa",
    ],
    # Note: Last names are optional in Lebanon, may have "Al-", "El-" prefix
    "last": [
        "Al-Khoury", "El-Khoury", "Al-Saad", "El-Saad", "Al-Hajj", "El-Hajj", "Al-Mawla", "El-Mawla",
        "Al-Ahmad", "El-Ahmad", "Al-Hassan", "El-Hassan", "Al-Ali", "El-Ali", "Al-Rashid", "El-Rashid",
        "Khoury", "Saad", "Hajj", "Mawla", "Ahmad", "Hassan", "Ali", "Rashid", "Karim", "Hamid",
    ],
}

# Lebanon mobile phone format: +961 + mobile (3 or 7[1-9]) + 6 digits = 8 digits total
# Domestic: 03XXXXXX, 71XXXXXX, 76XXXXXX, 78XXXXXX, 79XXXXXX (8 digits starting with 03 or 7[1-9])
# International: +9613XXXXXX or +9617[1-9]XXXXXX (8 digits after +961, NO leading 0 after +961)
# Mobile prefixes: 3, 71, 72, 73, 74, 75, 76, 78, 79
# Common mistake: +96103... (extra 0) - should be +9613...


def _generate_lb_phone(rng: random.Random) -> str:
    """Generate Lebanon phone number: +961 + mobile prefix (3 or 7[1-9]) + 6 digits = 8 digits after +961"""
    # Format: +961 + mobile prefix + 6 digits = 8 digits total after +961
    # Mobile prefix: 3 or 7[1-9] (71, 72, 73, 74, 75, 76, 78, 79)
    if rng.random() < 0.3:
        # 30% chance of prefix 3
        prefix = "3"
    else:
        # 70% chance of prefix 7[1-9]
        second_digit = rng.choice(["1", "2", "3", "4", "5", "6", "8", "9"])  # 7[1-9], excluding 77
        prefix = f"7{second_digit}"
    
    # Generate 6 digits (total 8 digits after prefix)
    rest = "".join(str(rng.randint(0, 9)) for _ in range(6))
    return f"+961{prefix}{rest}"


def _generate_lb_name(rng: random.Random, gender: str) -> str:
    """Generate Lebanese name - very flexible: 1-4 words, supports Latin and Arabic script, may have Al-/El- prefix"""
    first = rng.choice(LB_NAMES["male"] if gender == "male" else LB_NAMES["female"])
    
    # 25% chance of single word name
    if rng.random() < 0.25:
        return first
    
    # 30% chance of first + last name (2 words)
    if rng.random() < 0.55:
        last = rng.choice(LB_NAMES["last"])
        return f"{first} {last}"
    
    # 45% chance of first + middle + last (3-4 words)
    # Common pattern: first + middle + last (may have Al-/El- prefix)
    middle = rng.choice(LB_NAMES["male"] if gender == "male" else LB_NAMES["female"])
    last = rng.choice(LB_NAMES["last"])
    return f"{first} {middle} {last}"


def _generate_lb_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _validate_lb_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for LB profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Lebanon standards:
    - Full Name: Latin + Arabic script, 1-120 characters (1-4 words allowed, may have Al-/El- prefix)
    - Governorate: Must be in LB_ADMIN (Lebanon uses "Governorate" / "Mohafazat" not "State")
    - City: Must belong to governorate (City/Area)
    - Postal Code: OPTIONAL (Lebanon has NO standard postal code system)
      Accept: "", "0000", "00000", "N/A", "NA", or any placeholder
    - Phone: +961 + mobile (3 or 7[1-9]) + 6 digits = 8 digits after +961, NO leading 0 after +961
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18
    - Street: Soft validation, allows landmark-based address, no house number common
    - National ID: Optional field (no hard validation, no standard format)
    
    NOTE: Lebanon is "address-light, phone-heavy" market:
    - Phone: Common mistake is +96103... (extra 0) - should be +9613...
    - Address: Landmark-based, house numbers not common, don't hard-validate content
    - Name: Supports both Latin and Arabic script (Arabic/French/English Unicode range)
    - Postal Code: Does NOT exist - must be optional/nullable
    - National ID: Not standardized, treat as optional free-text
    """
    import re
    from datetime import datetime, date
    
    # Rule 1: Full Name - Latin + Arabic script, 1-120 characters
    # IMPORTANT: Very flexible - 1-4 words allowed, supports Arabic script, may have Al-/El- prefix
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 1 or len(full_name) > 120:
        return False
    
    # Regex: Latin letters + Arabic script (Unicode \u0600-\u06FF) + spaces and hyphens
    # This includes Arabic letters, numbers, and common Arabic punctuation
    # May contain "Al-", "El-" prefix in names
    if not re.match(r'^[A-Za-z\u0600-\u06FF\s-]{1,120}$', full_name):
        return False
    
    # Rule 2: Name must match gender (if name has multiple parts, check first name)
    gender = str(profile.get("gender", "")).lower().strip()
    if gender not in {"male", "female", "other"}:
        # Gender is optional in some systems, but if provided must be valid
        if gender:
            return False
    
    name_parts = full_name.split()
    if not name_parts:
        return False
    
    # Check first name against gender (single word names are OK)
    # Only check if gender is provided and name is in Latin script
    if gender in {"male", "female", "other"}:
        first = name_parts[0]
        # Skip "Mohammed" prefix (very common in Lebanon)
        if first == "Mohammed" and len(name_parts) > 1:
            first = name_parts[1]
        
        # Only validate if name is in Latin script (not Arabic)
        if re.match(r'^[A-Za-z]+$', first):
            if gender in {"male", "other"}:
                if first not in LB_NAMES["male"]:
                    return False
            elif gender == "female":
                if first not in LB_NAMES["female"]:
                    return False
    
    # Rule 3: Governorate exists - Lebanon uses "Governorate" / "Mohafazat" not "State"
    governorate = str(profile.get("state_or_region", "")).strip()
    if governorate not in LB_ADMIN:
        return False
    
    # Rule 4: City exists in governorate
    city = str(profile.get("city", "")).strip()
    if city not in LB_ADMIN[governorate]["cities"]:
        return False
    
    # Rule 5: Postal Code - OPTIONAL (Lebanon has NO standard postal code)
    # Accept: "", "0000", "00000", "N/A", "NA", or any placeholder
    postal_code = str(profile.get("postal_code", "")).strip()
    if postal_code:
        # If provided, accept common placeholder values
        postal_upper = postal_code.upper()
        if postal_upper in ("0000", "00000", "N/A", "NA"):
            pass  # Valid placeholder
        elif len(postal_code) in (4, 5) and postal_code.isdigit():
            pass  # Accept 4-5 digit placeholder
        else:
            # Reject invalid formats
            return False
    
    # Rule 6: Street - Soft validation (allows landmark-based address)
    # Lebanon addresses are landmark-based, house numbers not common
    # Format examples:
    # - "Hamra Street, Near ABC Bank" (Latin)
    # - "بيروت، الحمرا، قرب بنك ABC" (Arabic)
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 3:
        return False
    
    # Basic format check: must contain some letters and be reasonable length
    # Allow Latin, Arabic script, numbers, spaces, commas, etc.
    if not re.match(r'^[A-Za-z\u0600-\u06FF0-9\s/.,-]{3,200}$', street_address):
        return False
    
    # Rule 7: Phone - Must be +961 + mobile (3 or 7[1-9]) + 6 digits = 8 digits after +961
    # CRITICAL: NO leading 0 after +961 (common mistake: +96103... should be +9613...)
    phone = str(profile.get("phone", "")).strip()
    
    # Normalize: Remove 00961 prefix if present (convert to +961)
    if phone.startswith("00961"):
        phone = "+961" + phone[5:]
    
    if not phone.startswith("+961"):
        return False
    
    # Extract digits after +961
    phone_digits = phone[4:].replace(" ", "").replace("-", "")
    
    # Must be 8 digits total after +961
    if len(phone_digits) != 8 or not phone_digits.isdigit():
        return False
    
    # First digit after +961 must be 3 or 7 (mobile prefix)
    # CRITICAL: Must NOT start with 0 (common mistake: +96103...)
    if phone_digits[0] not in ["3", "7"]:
        return False
    
    # If starts with 7, second digit must be 1-9 (not 0, not 7)
    if phone_digits[0] == "7":
        if phone_digits[1] not in ["1", "2", "3", "4", "5", "6", "8", "9"]:
            return False
    
    # Rule 8: Birthday - ISO format (YYYY-MM-DD), valid date, age ≥18
    birthday = str(profile.get("birthday", ""))
    try:
        # Check format: YYYY-MM-DD
        if not re.match(r'^\d{4}-\d{2}-\d{2}$', birthday):
            return False
        
        birth_date = datetime.strptime(birthday, "%Y-%m-%d").date()
        today = date.today()
        age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
        
        # Age must be at least 18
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
    
    # Rule 9: National ID (optional field) - No hard validation
    # Lebanon has no standardized ID system (various ID types)
    # If provided, treat as free-text, no regex validation
    national_id = profile.get("national_id", "").strip() if profile.get("national_id") else ""
    # No validation for national_id - it's optional and not standardized
    
    return True


def generate_lb_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    governorate = rng.choice(list(LB_ADMIN.keys()))
    governorate_data = LB_ADMIN[governorate]

    city = rng.choice(list(governorate_data["cities"].keys()))
    city_data = governorate_data["cities"][city]

    area = rng.choice(list(city_data.keys()))

    gender = rng.choice(["male", "female"])
    full_name = _generate_lb_name(rng, gender)

    phone = _generate_lb_phone(rng)
    birthday = _generate_lb_dob(rng, 25, 65)
    
    # Postal code: Lebanon has NO standard postal code
    # 70% chance of empty, 30% chance of placeholder
    if rng.random() < 0.7:
        postal_code = ""
    else:
        postal_code = rng.choice(["0000", "00000", "N/A"])

    # Generate street address (landmark-based, house numbers not common)
    landmarks = ["ABC Bank", "City Center", "Main Market", "Hospital", "School", "Mosque"]
    landmark = rng.choice(landmarks)
    
    if rng.random() < 0.4:
        # 40% chance of street name format
        street_name = rng.choice(["Hamra Street", "Verdun Street", "Corniche", "Main Street"])
        street_address = f"{street_name}, {area}"
    else:
        # 60% chance of landmark-based address
        street_address = f"Near {landmark}, {area}"

    profile = {
        "country_iso_code": "LB",
        "country_name": get_country_name("LB"),
        "full_name": full_name,
        "city": city,
        "state_or_region": governorate,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }
    
    # National ID is optional (50% chance)
    if rng.random() < 0.5:
        # Generate a placeholder ID (no standard format)
        national_id = "".join(str(rng.randint(0, 9)) for _ in range(rng.randint(7, 12)))
        profile["national_id"] = national_id

    if not _validate_lb_profile(profile):
        raise RuntimeError("LB profile generation failed validation unexpectedly.")

    return profile


# Export postal code ranges for compatibility (empty - Lebanon has no postal codes)
LB_POSTCODE_RANGES = {}

