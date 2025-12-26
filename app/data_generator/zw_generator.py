"""
Zimbabwe (ZW) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing provinces/cities/streets)
- City/Street -> postal code (Zimbabwe has NO standard personal postal code system - optional/nullable)
- Soft street validation (allows landmark-based address, house number may be missing)
- Deterministic via seed (same seed => same output)

NOTE: Zimbabwe is "phone-centric & address-light" market:
- Phone rules are country-specific (+2637, mobile prefixes 071/073/077/078, no leading 0 after +263)
- Address format is not standardized (landmark-based, house number may be missing)
- Name is English/African style (1-4 words, can have middle name)
- Postal code does NOT exist for personal use (optional/nullable)
- National ID exists but format is not standardized (optional, allow A-Z, 0-9, -)
"""
import random
from typing import Dict, Any, Optional
from datetime import date

from .base import get_country_name


# Zimbabwe administrative hierarchy (Province -> City/Town -> Suburb/Area -> Street/Landmark)
# Zimbabwe has NO standard personal postal code system - postal_code is optional/nullable
ZW_ADMIN: Dict[str, Dict[str, Any]] = {
    "Harare": {
        "cities": {
            "Harare": {
                "suburbs": [
                    "Borrowdale", "Avondale", "Mount Pleasant", "Belgravia", "Mabelreign",
                    "Highlands", "Eastlea", "Hatfield", "Mabvuku", "Tafara",
                ],
            },
        },
    },
    "Bulawayo": {
        "cities": {
            "Bulawayo": {
                "suburbs": [
                    "City Center", "Suburbs", "Hillside", "Khumalo", "Burnside",
                ],
            },
        },
    },
    "Mashonaland West": {
        "cities": {
            "Chinhoyi": {
                "suburbs": ["City Center"],
            },
            "Kadoma": {
                "suburbs": ["City Center"],
            },
        },
    },
    "Mashonaland East": {
        "cities": {
            "Marondera": {
                "suburbs": ["City Center"],
            },
        },
    },
    "Mashonaland Central": {
        "cities": {
            "Bindura": {
                "suburbs": ["City Center"],
            },
        },
    },
    "Manicaland": {
        "cities": {
            "Mutare": {
                "suburbs": ["City Center"],
            },
        },
    },
    "Midlands": {
        "cities": {
            "Gweru": {
                "suburbs": ["City Center"],
            },
        },
    },
    "Masvingo": {
        "cities": {
            "Masvingo": {
                "suburbs": ["City Center"],
            },
        },
    },
    "Matabeleland North": {
        "cities": {
            "Hwange": {
                "suburbs": ["City Center"],
            },
        },
    },
    "Matabeleland South": {
        "cities": {
            "Gwanda": {
                "suburbs": ["City Center"],
            },
        },
    },
}

# Zimbabwean names dataset (English/African style: 1-4 words, can have middle name)
ZW_NAMES = {
    "male": [
        "John", "James", "Michael", "David", "Robert", "William", "Richard", "Joseph", "Thomas", "Charles",
        "Christopher", "Daniel", "Matthew", "Anthony", "Mark", "Donald", "Steven", "Paul", "Andrew", "Joshua",
        "Kenneth", "Kevin", "Brian", "George", "Edward", "Ronald", "Timothy", "Jason", "Jeffrey", "Ryan",
        "Tendai", "Tatenda", "Tawanda", "Tapiwa", "Tinashe", "Tonderai", "Tafadzwa", "Tongai", "Tafara", "Tendekai",
    ],
    "female": [
        "Mary", "Patricia", "Jennifer", "Linda", "Elizabeth", "Barbara", "Susan", "Jessica", "Sarah", "Karen",
        "Nancy", "Lisa", "Betty", "Margaret", "Sandra", "Ashley", "Kimberly", "Emily", "Donna", "Michelle",
        "Dorothy", "Carol", "Amanda", "Melissa", "Deborah", "Stephanie", "Rebecca", "Sharon", "Laura", "Cynthia",
        "Rumbidzai", "Rutendo", "Ruvimbo", "Rudo", "Rufaro", "Rumbidzai", "Rutendo", "Ruvimbo", "Rudo", "Rufaro",
    ],
    "last": [
        "Mugabe", "Tsvangirai", "Chamisa", "Mnangagwa", "Nkomo", "Muzenda", "Mugabe", "Tsvangirai", "Chamisa", "Mnangagwa",
        "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez",
    ],
}

# Zimbabwe mobile phone format: +263 + 7 + mobile prefix (071/073/077/078) + 5 digits = 9 digits total after +263
# Domestic: 07XXXXXXXX (9 digits starting with 07)
# International: +2637XXXXXXXX (9 digits after +263, NO leading 0 after +263)
# Mobile prefixes: 071, 073, 077, 078 (after +2637)
# Common mistake: +26307... (extra 0) - should be +2637...
ZW_MOBILE_PREFIXES = ["071", "073", "077", "078"]


def _generate_zw_phone(rng: random.Random) -> str:
    """Generate Zimbabwe phone number: +263 + 7 + mobile prefix (071/073/077/078) + 5 digits = 9 digits after +263"""
    # Format: +263 + 7 + mobile prefix (071/073/077/078) + 5 digits = 9 digits total after +263
    # Mobile prefix: 071, 073, 077, or 078 (after +2637)
    mobile_prefix = rng.choice(ZW_MOBILE_PREFIXES)  # 3 digits: 071, 073, 077, or 078
    # Generate 5 digits (total 9 digits after +2637)
    rest = "".join(str(rng.randint(0, 9)) for _ in range(5))
    return f"+2637{mobile_prefix}{rest}"


def _generate_zw_name(rng: random.Random, gender: str) -> str:
    """Generate Zimbabwean name - English/African style: 1-4 words, can have middle name"""
    first = rng.choice(ZW_NAMES["male"] if gender == "male" else ZW_NAMES["female"])
    
    # 20% chance of single word name
    if rng.random() < 0.2:
        return first
    
    # 30% chance of first + last (2 words)
    if rng.random() < 0.5:
        last = rng.choice(ZW_NAMES["last"])
        return f"{first} {last}"
    
    # 40% chance of first + middle + last (3 words)
    if rng.random() < 0.9:
        middle = rng.choice(ZW_NAMES["male"] if gender == "male" else ZW_NAMES["female"])
        last = rng.choice(ZW_NAMES["last"])
        return f"{first} {middle} {last}"
    
    # 10% chance of first + middle1 + middle2 + last (4 words)
    middle1 = rng.choice(ZW_NAMES["male"] if gender == "male" else ZW_NAMES["female"])
    middle2 = rng.choice(ZW_NAMES["male"] if gender == "male" else ZW_NAMES["female"])
    last = rng.choice(ZW_NAMES["last"])
    return f"{first} {middle1} {middle2} {last}"


def _generate_zw_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _validate_zw_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for ZW profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Zimbabwe standards:
    - Full Name: English/African style, 2-80 characters (flexible: 1-4 words, can have middle name)
    - Province: Must be in ZW_ADMIN (Zimbabwe has Province, not State)
    - City: Must belong to province
    - Postal Code: Optional/nullable (Zimbabwe has NO standard personal postal code system)
      Accept: "", "0000", "00000", "N/A", "NA", or any placeholder
    - Phone: +2637XXXXXXXX (9 digits after +263, mobile prefix 071/073/077/078, NO leading 0 after +263)
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18
    - Street: Soft validation, allows landmark-based address (common), house number may be missing
    - National ID: Optional field (format not standardized, allow A-Z, 0-9, -)
    
    NOTE: Zimbabwe is "phone-centric & address-light" market:
    - Phone: Common mistake is +26307... (extra 0) - should be +2637...
    - Address: Landmark-based address is common, house number may be missing, don't hard-validate content
    - Name: Flexible (2-80 chars, 1-4 words), English/African style
    - Postal Code: Does NOT exist (no standard personal postal code system) - must be optional/nullable
    - National ID: Exists but format is not standardized - optional for basic signup, may be required for KYC
    """
    import re
    from datetime import datetime, date
    
    # Rule 1: Full Name - English/African style, 2-80 characters
    # IMPORTANT: Flexible - can be 1-4 words, can have middle name
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 80:
        return False
    
    # Regex: Latin letters + spaces
    if not re.match(r'^[A-Za-z\s]{2,80}$', full_name):
        return False
    
    # Rule 2: Name can be 1-4 words (flexible, no minimum word count)
    # No validation on word count - Zimbabwean names are flexible
    
    # Rule 3: Province exists - Zimbabwe has Province, not State
    province = str(profile.get("state_or_region", "")).strip()
    if province not in ZW_ADMIN:
        return False
    
    # Rule 4: City exists in province
    city = str(profile.get("city", "")).strip()
    province_data = ZW_ADMIN[province]
    if city not in province_data["cities"]:
        return False
    
    # Rule 5: Postal Code - Optional/nullable (Zimbabwe has NO standard personal postal code system)
    # Accept: "", "0000", "00000", "N/A", "NA", or any placeholder
    postal_code = str(profile.get("postal_code", "")).strip()
    if postal_code:
        # If provided, accept common placeholder values
        postal_upper = postal_code.upper()
        if postal_upper in ("0000", "00000", "N/A", "NA"):
            pass  # Valid placeholder
        elif len(postal_code) <= 10:
            pass  # Accept any short placeholder (no validation, just reasonable length)
        else:
            # Reject invalid formats
            return False
    
    # Rule 6: Street - Soft validation (allows landmark-based address)
    # Zimbabwe addresses are landmark-based, house number may be missing
    # Format examples:
    # - "12 Samora Machel Avenue, Harare" (street + number + city)
    # - "Near TM Supermarket, Borrowdale, Harare" (landmark + suburb + city)
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 3:
        return False
    
    # Basic format check: must contain some letters and be reasonable length
    # Allow Latin letters, numbers, spaces, commas, periods, etc.
    if not re.match(r'^[A-Za-z0-9\s/.,-]{3,200}$', street_address):
        return False
    
    # Rule 7: Phone - Must be +2637XXXXXXXX (9 digits after +263)
    # CRITICAL: NO leading 0 after +263 (common mistake: +26307... should be +2637...)
    phone = str(profile.get("phone", "")).strip()
    
    # Normalize: Remove 00263 prefix if present (convert to +263)
    if phone.startswith("00263"):
        phone = "+263" + phone[5:]
    
    if not phone.startswith("+263"):
        return False
    
    # Extract digits after +263
    phone_digits = phone[4:].replace(" ", "").replace("-", "")
    
    # Must be 9 digits total after +263
    if len(phone_digits) != 9 or not phone_digits.isdigit():
        return False
    
    # First digit after +263 must be 7 (mobile indicator)
    # CRITICAL: Must NOT start with 0 (common mistake: +26307...)
    if phone_digits[0] != "7":
        return False
    
    # Next 3 digits must be mobile prefix (071, 073, 077, or 078)
    mobile_prefix = phone_digits[1:4]
    if mobile_prefix not in ZW_MOBILE_PREFIXES:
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
    
    # Rule 9: National ID (optional field) - Format not standardized, allow A-Z, 0-9, -
    # Zimbabwe National ID format: letters + numbers (e.g., 12-345678A90)
    # Not standardized & hard to regex strictly
    national_id = profile.get("national_id", "").strip() if profile.get("national_id") else ""
    if national_id:
        # If provided, validate format: allow A-Z, 0-9, -
        if not re.match(r'^[A-Z0-9-]{5,20}$', national_id.upper()):
            return False
    
    return True


def generate_zw_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    province = rng.choice(list(ZW_ADMIN.keys()))
    province_data = ZW_ADMIN[province]

    city_name = rng.choice(list(province_data["cities"].keys()))
    city_data = province_data["cities"][city_name]

    suburb = rng.choice(city_data["suburbs"])

    gender = rng.choice(["male", "female"])
    birthday = _generate_zw_dob(rng, 25, 65)
    full_name = _generate_zw_name(rng, gender)

    phone = _generate_zw_phone(rng)
    
    # Postal code: Optional/nullable (Zimbabwe has NO standard personal postal code system)
    # 80% chance of empty, 20% chance of placeholder
    if rng.random() < 0.8:
        postal_code = ""
    else:
        postal_code = rng.choice(["0000", "00000", "N/A"])

    # Generate street address (landmark-based address is common, house number may be missing)
    landmarks = ["TM Supermarket", "OK Supermarket", "Shoprite", "Hospital", "School", "Market"]
    landmark = rng.choice(landmarks)
    
    if rng.random() < 0.5:
        # 50% chance of landmark format
        street_address = f"Near {landmark}, {suburb}, {city_name}"
    else:
        # 50% chance of street + number format
        streets = ["Samora Machel Avenue", "Robert Mugabe Road", "First Street", "Second Street", "Main Street"]
        street = rng.choice(streets)
        house_number = rng.randint(1, 200)
        street_address = f"{house_number} {street}, {city_name}"

    profile = {
        "country_iso_code": "ZW",
        "country_name": get_country_name("ZW"),
        "full_name": full_name,
        "city": city_name,
        "state_or_region": province,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }
    
    # National ID is optional (30% chance - format not standardized)
    if rng.random() < 0.3:
        # Generate a placeholder ID (format: letters + numbers, e.g., 12-345678A90)
        id_part1 = "".join(str(rng.randint(0, 9)) for _ in range(2))
        id_part2 = "".join(str(rng.randint(0, 9)) for _ in range(6))
        id_letter = rng.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
        id_part3 = "".join(str(rng.randint(0, 9)) for _ in range(2))
        national_id = f"{id_part1}-{id_part2}{id_letter}{id_part3}"
        profile["national_id"] = national_id

    if not _validate_zw_profile(profile):
        raise RuntimeError("ZW profile generation failed validation unexpectedly.")

    return profile


# Export postal code ranges for compatibility (empty - Zimbabwe has no postal codes)
ZW_POSTCODE_RANGES = {}

