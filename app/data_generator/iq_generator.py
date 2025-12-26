"""
Iraq (IQ) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing governorates/cities/streets)
- City/Street -> postal code (Iraq has NO standard postal code - optional)
- Soft street validation (allows landmark-based address)
- Deterministic via seed (same seed => same output)

NOTE: Iraq is "high-variance" market:
- Phone rules are country-specific (+9647, no leading 0 after +964)
- Address format is not standardized (landmark-based, no house numbers)
- Name supports both Latin and Arabic script
- Postal code does NOT exist (optional/nullable)
- National ID is not standardized (various ID types, optional)
"""
import random
from typing import Dict, Any, Optional
from datetime import date

from .base import get_country_name


# Iraq administrative hierarchy (Governorate -> City -> Districts/Areas)
# Iraq has NO standard postal code system - postal_code is optional
IQ_ADMIN: Dict[str, Dict[str, Any]] = {
    "Baghdad": {
        "cities": {
            "Baghdad": {
                "Karrada": None,
                "Al-Mansour": None,
                "Al-Kadhimiya": None,
                "Al-Adhamiyah": None,
            },
        },
    },
    "Basra": {
        "cities": {
            "Basra": {
                "Al-Ashar": None,
                "Al-Qurna": None,
            },
        },
    },
    "Nineveh": {
        "cities": {
            "Mosul": {
                "Old City": None,
                "Al-Zahraa": None,
            },
        },
    },
    "Erbil": {
        "cities": {
            "Erbil": {
                "Ankawa": None,
                "City Center": None,
            },
        },
    },
    "Sulaymaniyah": {
        "cities": {
            "Sulaymaniyah": {
                "City Center": None,
                "Bakhtiyari": None,
            },
        },
    },
    "Najaf": {
        "cities": {
            "Najaf": {
                "Old City": None,
                "City Center": None,
            },
        },
    },
    "Karbala": {
        "cities": {
            "Karbala": {
                "Old City": None,
                "City Center": None,
            },
        },
    },
    "Anbar": {
        "cities": {
            "Ramadi": {
                "City Center": None,
                "Al-Andalus": None,
            },
        },
    },
    "Dhi Qar": {
        "cities": {
            "Nasiriyah": {
                "City Center": None,
                "Al-Habboubi": None,
            },
        },
    },
}

# Iraqi names dataset (very flexible: 1-4 words, supports Latin and Arabic script)
# Common Iraqi names (Latin transliteration)
IQ_NAMES = {
    "male": [
        "Mohammad", "Ahmed", "Ali", "Hassan", "Hussain", "Omar", "Yusuf", "Ibrahim", "Hamid", "Karim",
        "Rashid", "Nasir", "Farid", "Sami", "Tariq", "Zahir", "Bashir", "Jamil", "Nadir", "Wali",
        "John", "Michael", "David", "Robert", "William",
    ],
    "female": [
        "Fatima", "Ayesha", "Zainab", "Maryam", "Aisha", "Hafsa", "Khadija", "Sana", "Amina", "Zara",
        "Hania", "Mariam", "Aiza", "Hoorain", "Eshaal", "Zunaira", "Hareem", "Anaya", "Zoya", "Hira",
        "Sarah", "Emily", "Sophia", "Emma", "Olivia",
    ],
    # Note: Last names are optional in Iraq
    "last": [
        "Al-Maliki", "Al-Abadi", "Al-Sadr", "Al-Hakim", "Al-Jaafari", "Al-Kadhimi", "Al-Sistani", "Al-Najafi",
        "Khan", "Ahmed", "Ali", "Hassan", "Hussain", "Malik", "Rashid", "Karim", "Hamid", "Nasir",
    ],
}

# Iraq mobile phone format: +964 + 7XXXXXXXXX (10 digits total)
# Domestic: 07XXXXXXXXX (11 digits starting with 07)
# International: +9647XXXXXXXXX (10 digits after +964, NO leading 0 after +964)
# Mobile prefix: 7 (after +964)
# Common mistake: +96407... (extra 0) - should be +9647...


def _generate_iq_phone(rng: random.Random) -> str:
    """Generate Iraq phone number: +9647 + 9 digits (mobile format)"""
    # Format: +9647 + 9 digits = 10 digits total after +964
    # Mobile starts with 7, followed by 9 more digits
    # Total length: 10 digits after +964
    mobile_digit = "7"
    # Generate 9 digits (total 10 digits after 7)
    rest = "".join(str(rng.randint(0, 9)) for _ in range(9))
    return f"+964{mobile_digit}{rest}"


def _generate_iq_name(rng: random.Random, gender: str) -> str:
    """Generate Iraqi name - very flexible: 1-4 words, supports Latin and Arabic script"""
    first = rng.choice(IQ_NAMES["male"] if gender == "male" else IQ_NAMES["female"])
    
    # 30% chance of single word name
    if rng.random() < 0.3:
        return first
    
    # 30% chance of first + last name (2 words)
    if rng.random() < 0.5:
        last = rng.choice(IQ_NAMES["last"])
        return f"{first} {last}"
    
    # 40% chance of first + middle + last (3-4 words)
    # Common pattern: "Mohammad" + first name + last name
    # Or: first name + father's name + last name
    if first == "Mohammad" or rng.random() < 0.3:
        # Add middle name (could be father's name)
        middle = rng.choice(IQ_NAMES["male"] if gender == "male" else IQ_NAMES["female"])
        last = rng.choice(IQ_NAMES["last"])
        return f"{first} {middle} {last}"
    else:
        last = rng.choice(IQ_NAMES["last"])
        return f"{first} {last}"


def _generate_iq_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _validate_iq_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for IQ profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Iraq standards:
    - Full Name: Latin + Arabic script, 1-120 characters (1-4 words allowed, no last name required)
    - Governorate: Must be in IQ_ADMIN (Iraq uses "Governorate" / "Muhafazah" not "State")
    - City: Must belong to governorate (required)
    - Postal Code: OPTIONAL (Iraq has NO standard postal code system)
      Accept: "", "00000", "N/A", "NA", or any 5-digit placeholder
    - Phone: +9647XXXXXXXXX (10 digits after +964, mobile starts with 7, NO leading 0 after +964)
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18
    - Street: Soft validation, allows landmark-based address, no hard content check
    - National ID: Optional field (various ID types, no hard validation)
    
    NOTE: Iraq is "high-variance" market:
    - Phone: Common mistake is +96407... (extra 0) - should be +9647...
    - Address: Landmark-based, no house numbers, don't hard-validate content
    - Name: Supports both Latin and Arabic script (Arabic Unicode range)
    - Postal Code: Does NOT exist - must be optional/nullable
    - National ID: Not standardized, treat as optional free-text
    """
    import re
    from datetime import datetime, date
    
    # Rule 1: Full Name - Latin + Arabic script, 1-120 characters
    # IMPORTANT: Very flexible - 1-4 words allowed, supports Arabic script
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 1 or len(full_name) > 120:
        return False
    
    # Regex: Latin letters + Arabic script (Unicode \u0600-\u06FF) + spaces
    # This includes Arabic letters, numbers, and common Arabic punctuation
    if not re.match(r'^[A-Za-z\u0600-\u06FF\s]{1,120}$', full_name):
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
        # Skip "Mohammad" prefix (very common in Iraq)
        if first == "Mohammad" and len(name_parts) > 1:
            first = name_parts[1]
        
        # Only validate if name is in Latin script (not Arabic)
        if re.match(r'^[A-Za-z]+$', first):
            if gender in {"male", "other"}:
                if first not in IQ_NAMES["male"]:
                    return False
            elif gender == "female":
                if first not in IQ_NAMES["female"]:
                    return False
    
    # Rule 3: Governorate exists - Iraq uses "Governorate" / "Muhafazah" not "State"
    governorate = str(profile.get("state_or_region", "")).strip()
    if governorate not in IQ_ADMIN:
        return False
    
    # Rule 4: City exists in governorate
    city = str(profile.get("city", "")).strip()
    if city not in IQ_ADMIN[governorate]["cities"]:
        return False
    
    # Rule 5: Postal Code - OPTIONAL (Iraq has NO standard postal code)
    # Accept: "", "00000", "N/A", "NA", or any 5-digit placeholder
    postal_code = str(profile.get("postal_code", "")).strip()
    if postal_code:
        # If provided, accept common placeholder values
        if postal_code.upper() in ("N/A", "NA", "00000", "0000"):
            pass  # Valid placeholder
        elif len(postal_code) == 5 and postal_code.isdigit():
            pass  # Accept 5-digit placeholder
        else:
            # Reject invalid formats
            return False
    
    # Rule 6: Street - Soft validation (allows landmark-based address)
    # Iraq addresses are landmark-based, no house numbers
    # Format examples:
    # - "Near Al-Kindi Hospital, Karrada" (Latin)
    # - "بغداد، الكرادة، قرب مستشفى الكندي" (Arabic)
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 3:
        return False
    
    # Basic format check: must contain some letters and be reasonable length
    # Allow Latin, Arabic script, numbers, spaces, commas, etc.
    if not re.match(r'^[A-Za-z\u0600-\u06FF0-9\s/.,-]{3,200}$', street_address):
        return False
    
    # Rule 7: Phone - Must be +9647XXXXXXXXX (10 digits after +964)
    # CRITICAL: NO leading 0 after +964 (common mistake: +96407... should be +9647...)
    phone = str(profile.get("phone", "")).strip()
    
    # Normalize: Remove 00964 prefix if present (convert to +964)
    if phone.startswith("00964"):
        phone = "+964" + phone[5:]
    
    if not phone.startswith("+964"):
        return False
    
    # Extract digits after +964
    phone_digits = phone[4:].replace(" ", "").replace("-", "")
    
    # Must be 10 digits total after +964
    if len(phone_digits) != 10 or not phone_digits.isdigit():
        return False
    
    # First digit after +964 must be 7 (mobile prefix)
    # CRITICAL: Must NOT start with 0 (common mistake: +96407...)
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
    # Iraq has no standardized ID system (various ID types)
    # If provided, treat as free-text, no regex validation
    national_id = profile.get("national_id", "").strip() if profile.get("national_id") else ""
    # No validation for national_id - it's optional and not standardized
    
    return True


def generate_iq_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    governorate = rng.choice(list(IQ_ADMIN.keys()))
    governorate_data = IQ_ADMIN[governorate]

    city = rng.choice(list(governorate_data["cities"].keys()))
    city_data = governorate_data["cities"][city]

    district = rng.choice(list(city_data.keys()))

    gender = rng.choice(["male", "female"])
    full_name = _generate_iq_name(rng, gender)

    phone = _generate_iq_phone(rng)
    birthday = _generate_iq_dob(rng, 25, 65)
    
    # Postal code: Iraq has NO standard postal code
    # 70% chance of empty, 30% chance of placeholder
    if rng.random() < 0.7:
        postal_code = ""
    else:
        postal_code = rng.choice(["00000", "N/A", "0000"])

    # Generate street address (landmark-based, no house numbers)
    landmarks = ["Al-Kindi Hospital", "City Center", "Main Market", "University", "Mosque"]
    landmark = rng.choice(landmarks)
    
    if rng.random() < 0.5:
        # Format: "Near [landmark], [district]"
        street_address = f"Near {landmark}, {district}"
    else:
        # Format: "[district], Near [landmark]"
        street_address = f"{district}, Near {landmark}"

    profile = {
        "country_iso_code": "IQ",
        "country_name": get_country_name("IQ"),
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
        national_id = "".join(str(rng.randint(0, 9)) for _ in range(rng.randint(8, 12)))
        profile["national_id"] = national_id

    if not _validate_iq_profile(profile):
        raise RuntimeError("IQ profile generation failed validation unexpectedly.")

    return profile


# Export postal code ranges for compatibility (empty - Iraq has no postal codes)
IQ_POSTCODE_RANGES = {}

