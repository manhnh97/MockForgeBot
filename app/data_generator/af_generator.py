"""
Afghanistan (AF) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing provinces/cities/streets)
- City/Street -> postal code (Afghanistan has NO standard postal code - optional)
- Soft street validation (allows landmark-based address)
- Deterministic via seed (same seed => same output)

NOTE: Afghanistan is "high edge-case" market:
- Phone rules are country-specific (+937, no leading 0 after +93)
- Address format is not standardized (landmark-based, no house numbers)
- Name supports both Latin and Arabic script (Dari/Pashto)
- Postal code does NOT exist (optional/nullable)
- National ID is not standardized (Tazkira/e-Tazkira, optional)
"""
import random
from typing import Dict, Any, Optional
from datetime import date

from .base import get_country_name


# Afghanistan administrative hierarchy (Province -> City/District -> Areas)
# Afghanistan has NO standard postal code system - postal_code is optional
AF_ADMIN: Dict[str, Dict[str, Any]] = {
    "Kabul": {
        "cities": {
            "Kabul": {
                "Pul-e-Surkh": None,
                "Karte Seh": None,
                "Wazir Akbar Khan": None,
                "Shahr-e-Naw": None,
            },
        },
    },
    "Herat": {
        "cities": {
            "Herat": {
                "Old City": None,
                "Jami District": None,
            },
        },
    },
    "Balkh": {
        "cities": {
            "Mazar-i-Sharif": {
                "Blue Mosque Area": None,
                "Downtown": None,
            },
        },
    },
    "Nangarhar": {
        "cities": {
            "Jalalabad": {
                "City Center": None,
                "Airport Road": None,
            },
        },
    },
    "Kandahar": {
        "cities": {
            "Kandahar": {
                "City Center": None,
                "Airport Road": None,
            },
        },
    },
    "Ghazni": {
        "cities": {
            "Ghazni": {
                "Old City": None,
                "City Center": None,
            },
        },
    },
    "Kunduz": {
        "cities": {
            "Kunduz": {
                "City Center": None,
                "Main Road": None,
            },
        },
    },
    "Badakhshan": {
        "cities": {
            "Fayzabad": {
                "City Center": None,
                "Main Street": None,
            },
        },
    },
}

# Afghan names dataset (very flexible: 1-4 words, supports Latin and Arabic script)
# Common Afghan names (Latin transliteration)
AF_NAMES = {
    "male": [
        "Ahmad", "Mohammad", "Ali", "Hassan", "Hussain", "Omar", "Yusuf", "Ibrahim", "Hamid", "Karim",
        "Rashid", "Nasir", "Farid", "Sami", "Tariq", "Zahir", "Bashir", "Jamil", "Nadir", "Wali",
        "John", "Michael", "David", "Robert", "William",
    ],
    "female": [
        "Fatima", "Ayesha", "Zainab", "Maryam", "Aisha", "Hafsa", "Khadija", "Sana", "Amina", "Zara",
        "Hania", "Mariam", "Aiza", "Hoorain", "Eshaal", "Zunaira", "Hareem", "Anaya", "Zoya", "Hira",
        "Sarah", "Emily", "Sophia", "Emma", "Olivia",
    ],
    # Note: Last names are optional in Afghanistan
    "last": [
        "Khan", "Ahmad", "Ali", "Hassan", "Hussain", "Malik", "Rashid", "Karim", "Hamid", "Nasir",
        "Farid", "Tariq", "Zahir", "Bashir", "Jamil", "Nadir", "Wali", "Sami", "Rahim", "Aziz",
    ],
}

# Afghanistan mobile phone format: +93 + 7XXXXXXXX (9 digits total)
# Domestic: 07XXXXXXXX (10 digits starting with 07)
# International: +937XXXXXXXX (9 digits after +93, NO leading 0 after +93)
# Mobile prefix: 7 (after +93)
# Common mistake: +9307... (extra 0) - should be +937...


def _generate_af_phone(rng: random.Random) -> str:
    """Generate Afghanistan phone number: +937 + 8 digits (mobile format)"""
    # Format: +937 + 8 digits = 9 digits total after +93
    # Mobile starts with 7, followed by 8 more digits
    # Total length: 9 digits after +93
    mobile_digit = "7"
    # Generate 8 digits (total 9 digits after 7)
    rest = "".join(str(rng.randint(0, 9)) for _ in range(8))
    return f"+93{mobile_digit}{rest}"


def _generate_af_name(rng: random.Random, gender: str) -> str:
    """Generate Afghan name - very flexible: 1-4 words, supports Latin and Arabic script"""
    first = rng.choice(AF_NAMES["male"] if gender == "male" else AF_NAMES["female"])
    
    # 30% chance of single word name
    if rng.random() < 0.3:
        return first
    
    # 30% chance of first + last name (2 words)
    if rng.random() < 0.5:
        last = rng.choice(AF_NAMES["last"])
        return f"{first} {last}"
    
    # 40% chance of first + middle + last (3-4 words)
    # Common pattern: "Mohammad" + first name + last name
    if first == "Mohammad" or rng.random() < 0.3:
        # Add middle name
        middle = rng.choice(AF_NAMES["male"] if gender == "male" else AF_NAMES["female"])
        last = rng.choice(AF_NAMES["last"])
        return f"{first} {middle} {last}"
    else:
        last = rng.choice(AF_NAMES["last"])
        return f"{first} {last}"


def _generate_af_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _validate_af_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for AF profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Afghanistan standards:
    - Full Name: Latin + Arabic script (Dari/Pashto), 1-100 characters (1-4 words allowed, no last name required)
    - Province: Must be in AF_ADMIN (Afghanistan uses "Province" not "State")
    - City: Must belong to province (City/District)
    - Postal Code: OPTIONAL (Afghanistan has NO standard postal code system)
      Accept: "", "0000", "N/A", "NA", or any 4-5 digit placeholder
    - Phone: +937XXXXXXXX (9 digits after +93, mobile starts with 7, NO leading 0 after +93)
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18
    - Street: Soft validation, allows landmark-based address, no hard content check
    - National ID: Optional field (Tazkira/e-Tazkira, no hard validation)
    
    NOTE: Afghanistan is "high edge-case" market:
    - Phone: Common mistake is +9307... (extra 0) - should be +937...
    - Address: Landmark-based, no house numbers, don't hard-validate content
    - Name: Supports both Latin and Arabic script (Dari/Pashto Unicode range)
    - Postal Code: Does NOT exist - must be optional/nullable
    - National ID: Not standardized, treat as optional free-text
    """
    import re
    from datetime import datetime, date
    
    # Rule 1: Full Name - Latin + Arabic script (Dari/Pashto), 1-100 characters
    # IMPORTANT: Very flexible - 1-4 words allowed, supports Arabic script
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 1 or len(full_name) > 100:
        return False
    
    # Regex: Latin letters + Arabic script (Unicode \u0600-\u06FF) + spaces
    # This includes Arabic letters, numbers, and common Arabic punctuation
    if not re.match(r'^[A-Za-z\u0600-\u06FF\s]{1,100}$', full_name):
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
        # Skip "Mohammad" prefix (very common in Afghanistan)
        if first == "Mohammad" and len(name_parts) > 1:
            first = name_parts[1]
        
        # Only validate if name is in Latin script (not Arabic)
        if re.match(r'^[A-Za-z]+$', first):
            if gender in {"male", "other"}:
                if first not in AF_NAMES["male"]:
                    return False
            elif gender == "female":
                if first not in AF_NAMES["female"]:
                    return False
    
    # Rule 3: Province exists - Afghanistan uses "Province" not "State"
    province = str(profile.get("state_or_region", "")).strip()
    if province not in AF_ADMIN:
        return False
    
    # Rule 4: City exists in province
    city = str(profile.get("city", "")).strip()
    if city not in AF_ADMIN[province]["cities"]:
        return False
    
    # Rule 5: Postal Code - OPTIONAL (Afghanistan has NO standard postal code)
    # Accept: "", "0000", "N/A", "NA", or any 4-5 digit placeholder
    postal_code = str(profile.get("postal_code", "")).strip()
    if postal_code:
        # If provided, accept common placeholder values
        if postal_code.upper() in ("N/A", "NA", "0000", "00000"):
            pass  # Valid placeholder
        elif len(postal_code) in (4, 5) and postal_code.isdigit():
            pass  # Accept 4-5 digit placeholder
        else:
            # Reject invalid formats
            return False
    
    # Rule 6: Street - Soft validation (allows landmark-based address)
    # Afghanistan addresses are landmark-based, no house numbers
    # Format examples:
    # - "House near Pul-e-Surkh"
    # - "District 5, Karte Seh"
    # - "Near Blue Mosque"
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 3:
        return False
    
    # Basic format check: must contain some letters and be reasonable length
    # Allow Latin, Arabic script, numbers, spaces, commas, etc.
    if not re.match(r'^[A-Za-z\u0600-\u06FF0-9\s/.,-]{3,200}$', street_address):
        return False
    
    # Rule 7: Phone - Must be +937XXXXXXXX (9 digits after +93)
    # CRITICAL: NO leading 0 after +93 (common mistake: +9307... should be +937...)
    phone = str(profile.get("phone", "")).strip()
    
    # Normalize: Remove 0093 prefix if present (convert to +93)
    if phone.startswith("0093"):
        phone = "+93" + phone[4:]
    
    if not phone.startswith("+93"):
        return False
    
    # Extract digits after +93
    phone_digits = phone[3:].replace(" ", "").replace("-", "")
    
    # Must be 9 digits total after +93
    if len(phone_digits) != 9 or not phone_digits.isdigit():
        return False
    
    # First digit after +93 must be 7 (mobile prefix)
    # CRITICAL: Must NOT start with 0 (common mistake: +9307...)
    if phone_digits[0] != "7":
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
    # Afghanistan has no standardized ID system (Tazkira/e-Tazkira)
    # If provided, treat as free-text, no regex validation
    national_id = profile.get("national_id", "").strip() if profile.get("national_id") else ""
    # No validation for national_id - it's optional and not standardized
    
    return True


def generate_af_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    province = rng.choice(list(AF_ADMIN.keys()))
    province_data = AF_ADMIN[province]

    city = rng.choice(list(province_data["cities"].keys()))
    city_data = province_data["cities"][city]

    area = rng.choice(list(city_data.keys()))

    gender = rng.choice(["male", "female"])
    full_name = _generate_af_name(rng, gender)

    phone = _generate_af_phone(rng)
    birthday = _generate_af_dob(rng, 25, 65)
    
    # Postal code: Afghanistan has NO standard postal code
    # 70% chance of empty, 30% chance of placeholder
    if rng.random() < 0.7:
        postal_code = ""
    else:
        postal_code = rng.choice(["0000", "N/A", "00000"])

    # Generate street address (landmark-based, no house numbers)
    if rng.random() < 0.5:
        # Format: "House near [landmark]"
        street_address = f"House near {area}"
    else:
        # Format: "District X, [area]"
        district = rng.randint(1, 10)
        street_address = f"District {district}, {area}"

    profile = {
        "country_iso_code": "AF",
        "country_name": get_country_name("AF"),
        "full_name": full_name,
        "city": city,
        "state_or_region": province,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }
    
    # National ID is optional (50% chance)
    if rng.random() < 0.5:
        # Generate a placeholder ID (no standard format)
        national_id = "".join(str(rng.randint(0, 9)) for _ in range(rng.randint(8, 12)))
        profile["national_id"] = national_id

    if not _validate_af_profile(profile):
        raise RuntimeError("AF profile generation failed validation unexpectedly.")

    return profile


# Export postal code ranges for compatibility (empty - Afghanistan has no postal codes)
AF_POSTCODE_RANGES = {}

