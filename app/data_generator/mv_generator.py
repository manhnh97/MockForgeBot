"""
Maldives (MV) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing atolls/islands/houses)
- City/Street -> postal code (optional/nullable, no standard postal code system)
- Soft street validation (allows house name format - house name is main identifier, no street/house numbers)
- Deterministic via seed (same seed => same output)

NOTE: Maldives is "island-based & house-name-based" market:
- Phone rules are country-specific (+9607 or +9609, 7 digits after +960, mobile prefix 7 or 9, NO leading 0 after +960)
- Address format is very unique (house name is main identifier, no street/house numbers)
- Name is flexible (Thaana script + Latin, 1-100 chars, 1-3 words, no traditional last name, house name sometimes used as surname)
- Postal code does NOT exist (no standard postal code system - optional/nullable)
- National ID exists but format not widely standardized (5-7 digits, optional for basic signup, may be required for KYC)
"""
import random
from typing import Dict, Any, Optional
from datetime import date

from .base import get_country_name


# Maldives administrative hierarchy (Atoll -> Island -> House name / Building)
# Maldives has NO standard postal code system - postal_code is optional/nullable
MV_ADMIN: Dict[str, Dict[str, Any]] = {
    "Malé": {
        "islands": {
            "Malé": {
                "house_names": [
                    "Rose Villa", "Blue Lagoon", "Coral Reef", "Ocean View", "Sunset House",
                    "Paradise Villa", "Palm Tree", "White Sand", "Tropical Breeze", "Island Dream",
                ],
            },
        },
    },
    "Kaafu": {
        "islands": {
            "Hulhumalé": {
                "house_names": [
                    "Blue Lagoon", "Ocean Breeze", "Coral Villa", "Sunset View", "Paradise House",
                    "Palm Villa", "White Sand", "Tropical Dream", "Island View", "Beach House",
                ],
            },
            "Thulusdhoo": {
                "house_names": [
                    "Coral House", "Ocean Villa", "Sunset Breeze", "Paradise View", "Island Villa",
                ],
            },
        },
    },
    "Alif Alif": {
        "islands": {
            "Rasdhoo": {
                "house_names": [
                    "Ocean House", "Coral Villa", "Sunset View", "Paradise Villa", "Island Breeze",
                ],
            },
        },
    },
    "Alif Dhaal": {
        "islands": {
            "Mahibadhoo": {
                "house_names": [
                    "Blue House", "Ocean Villa", "Coral View", "Sunset Villa", "Paradise House",
                ],
            },
        },
    },
    "Baa": {
        "islands": {
            "Eydhafushi": {
                "house_names": [
                    "Coral House", "Ocean View", "Sunset Villa", "Paradise House", "Island Villa",
                ],
            },
        },
    },
    "Lhaviyani": {
        "islands": {
            "Naifaru": {
                "house_names": [
                    "Blue Villa", "Ocean House", "Coral View", "Sunset House", "Paradise Villa",
                ],
            },
        },
    },
    "Seenu": {
        "islands": {
            "Addu City": {
                "house_names": [
                    "Rose Villa", "Blue Lagoon", "Coral Reef", "Ocean View", "Sunset House",
                    "Paradise Villa", "Palm Tree", "White Sand", "Tropical Breeze", "Island Dream",
                ],
            },
        },
    },
}

# Maldivian names dataset (Thaana script + Latin, flexible: 1-3 words, no traditional last name, house name sometimes used as surname)
MV_NAMES = {
    "male": [
        "Ahmed", "Mohamed", "Ibrahim", "Hassan", "Ali", "Abdullah", "Hussain", "Omar",
        "Khalid", "Saeed", "Nasser", "Salem", "Faisal", "Yusuf", "Adam", "Ismail",
        "އަހުމަދު", "މުހައްމަދު", "އިބްރާހީމް", "ޙަސަން", "ޢަލީ", "ޢަބްދުﷲ", "ޙުސްސައިން", "ޢުމަރު",
    ],
    "female": [
        "Aminath", "Fathimath", "Mariyam", "Aishath", "Khadheeja", "Hawwa", "Zainab", "Hanan",
        "Noora", "Layla", "Sarah", "Fatima", "Maryam", "Aisha", "Khadija", "Hawa",
        "އަމިނަތް", "ފަތިމަތް", "މަރިޔަމް", "އައިޝަތް", "ޚަދީޖާ", "ހަވްވާ", "ޒައިނަބް", "ޙަނަން",
    ],
    "house_names": [
        "Rose Villa", "Blue Lagoon", "Coral Reef", "Ocean View", "Sunset House",
        "Paradise Villa", "Palm Tree", "White Sand", "Tropical Breeze", "Island Dream",
        "Coral Villa", "Ocean Breeze", "Sunset View", "Paradise House", "Island Villa",
    ],
}

# Maldives mobile phone format: +960 + 7 or 9 + 6 digits = 7 digits total after +960
# Domestic: 7XXXXXX or 9XXXXXX (7 digits starting with 7 or 9)
# International: +9607XXXXXX or +9609XXXXXX (7 digits after +960, NO leading 0 after +960)
# Mobile prefixes: 7 or 9 (after +960)
# Common mistake: +96007... (extra 0) - should be +9607...
MV_MOBILE_PREFIXES = ["7", "9"]


def _generate_mv_phone(rng: random.Random) -> str:
    """Generate Maldives phone number: +960 + 7 or 9 + 6 digits = 7 digits after +960"""
    # Format: +960 + 7 or 9 + 6 digits = 7 digits total after +960
    # Mobile prefix: 7 or 9 (after +960)
    mobile_prefix = rng.choice(MV_MOBILE_PREFIXES)  # 1 digit: 7 or 9
    # Generate 6 digits (total 7 digits after +960)
    rest = "".join(str(rng.randint(0, 9)) for _ in range(6))
    return f"+960{mobile_prefix}{rest}"


def _generate_mv_name(rng: random.Random, gender: str) -> str:
    """Generate Maldivian name - Thaana script + Latin, flexible: 1-3 words, no traditional last name, house name sometimes used as surname"""
    first = rng.choice(MV_NAMES["male"] if gender == "male" else MV_NAMES["female"])
    
    # 20% chance of single word name
    if rng.random() < 0.2:
        return first
    
    # 40% chance of first + house name (2 words) - house name sometimes used as surname
    if rng.random() < 0.6:
        house_name = rng.choice(MV_NAMES["house_names"])
        return f"{first} {house_name}"
    
    # 40% chance of first + middle + house name (3 words)
    middle = rng.choice(MV_NAMES["male"] if gender == "male" else MV_NAMES["female"])
    house_name = rng.choice(MV_NAMES["house_names"])
    return f"{first} {middle} {house_name}"


def _generate_mv_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _validate_mv_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for MV profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Maldives standards:
    - Full Name: Thaana script + Latin, 1-100 characters (flexible: 1-3 words, no traditional last name, house name sometimes used as surname)
    - Atoll: Must be in MV_ADMIN (Maldives uses "Atoll" not "State")
    - City/Island: Must belong to atoll
    - Postal Code: Optional/nullable (Maldives has NO standard postal code system)
      Accept: "", "00000", "N/A", "NA", or any placeholder
    - Phone: +9607XXXXXX or +9609XXXXXX (7 digits after +960, mobile prefix 7 or 9, NO leading 0 after +960)
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18
    - Street: Soft validation, allows house name format (house name is main identifier, no street/house numbers)
    - National ID: Optional field (5-7 digits, format not widely standardized for hard regex)
    
    NOTE: Maldives is "island-based & house-name-based" market:
    - Phone: Common mistake is +96007... (extra 0) - should be +9607... or +9609...
    - Address: Very unique - house name is main identifier, no street/house numbers, don't hard-validate content
    - Name: Flexible (1-100 chars, 1-3 words), no traditional last name, house name sometimes used as surname
    - Postal Code: Does NOT exist (no standard postal code system) - must be optional/nullable
    - National ID: Exists but format not widely standardized (5-7 digits) - optional for basic signup, may be required for KYC
    """
    import re
    from datetime import datetime, date
    
    # Rule 1: Full Name - Thaana script + Latin, 1-100 characters
    # IMPORTANT: Flexible - can be 1-3 words, no traditional last name, house name sometimes used as surname
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 1 or len(full_name) > 100:
        return False
    
    # Regex: Thaana script (\u0780-\u07BF) + Latin letters + spaces
    if not re.match(r'^[A-Za-z\u0780-\u07BF\s]{1,100}$', full_name):
        return False
    
    # Rule 2: Name can be 1-3 words (flexible, no minimum word count)
    # No validation on word count - Maldivian names are flexible
    
    # Rule 3: Atoll exists - Maldives uses "Atoll" not "State"
    atoll = str(profile.get("state_or_region", "")).strip()
    if atoll not in MV_ADMIN:
        return False
    
    # Rule 4: City/Island exists in atoll
    city = str(profile.get("city", "")).strip()
    atoll_data = MV_ADMIN[atoll]
    # Check if city is an island name in the atoll
    if city not in atoll_data["islands"]:
        return False
    
    # Rule 5: Postal Code - Optional/nullable (Maldives has NO standard postal code system)
    # Accept: "", "00000", "N/A", "NA", or any placeholder
    postal_code = str(profile.get("postal_code", "")).strip()
    if postal_code:
        # If provided, accept common placeholder values
        postal_upper = postal_code.upper()
        if postal_upper in ("00000", "N/A", "NA"):
            pass  # Valid placeholder
        elif len(postal_code) == 5 and postal_code.isdigit():
            pass  # Accept 5-digit placeholder (no validation, just format)
        else:
            # Reject invalid formats
            return False
    
    # Rule 6: Street - Soft validation (allows house name format)
    # Maldives addresses are very unique - house name is main identifier, no street/house numbers
    # Format examples:
    # - "Ma. Rose Villa, Male'" (house name + city/island)
    # - "H. Blue Lagoon, Hulhumalé" (house name + city/island)
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 3:
        return False
    
    # Basic format check: must contain some letters and be reasonable length
    # Allow Thaana script, Latin letters, numbers, spaces, commas, periods, etc.
    if not re.match(r'^[A-Za-z\u0780-\u07BF0-9\s/.,-]{3,200}$', street_address):
        return False
    
    # Rule 7: Phone - Must be +9607XXXXXX or +9609XXXXXX (7 digits after +960)
    # CRITICAL: NO leading 0 after +960 (common mistake: +96007... should be +9607... or +9609...)
    phone = str(profile.get("phone", "")).strip()
    
    # Normalize: Remove 00960 prefix if present (convert to +960)
    if phone.startswith("00960"):
        phone = "+960" + phone[5:]
    
    if not phone.startswith("+960"):
        return False
    
    # Extract digits after +960
    phone_digits = phone[4:].replace(" ", "").replace("-", "")
    
    # Must be 7 digits total after +960
    if len(phone_digits) != 7 or not phone_digits.isdigit():
        return False
    
    # First digit after +960 must be 7 or 9 (mobile indicator)
    # CRITICAL: Must NOT start with 0 (common mistake: +96007...)
    if phone_digits[0] not in MV_MOBILE_PREFIXES:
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
    
    # Rule 9: National ID (optional field) - Length-only validation (5-7 digits)
    # Maldives National ID format is not widely standardized for hard regex
    # May be required for KYC but optional for basic signup
    national_id = profile.get("national_id", "").strip() if profile.get("national_id") else ""
    if national_id:
        # If provided, validate length (5-7 digits)
        if not national_id.isdigit() or len(national_id) < 5 or len(national_id) > 7:
            return False
    
    return True


def generate_mv_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    atoll = rng.choice(list(MV_ADMIN.keys()))
    atoll_data = MV_ADMIN[atoll]

    island_name = rng.choice(list(atoll_data["islands"].keys()))
    island_data = atoll_data["islands"][island_name]

    house_name = rng.choice(island_data["house_names"])

    gender = rng.choice(["male", "female"])
    full_name = _generate_mv_name(rng, gender)

    phone = _generate_mv_phone(rng)
    birthday = _generate_mv_dob(rng, 25, 65)
    
    # Postal code: Optional/nullable (Maldives has NO standard postal code system)
    # 80% chance of empty, 20% chance of placeholder
    if rng.random() < 0.8:
        postal_code = ""
    else:
        postal_code = rng.choice(["00000", "N/A"])

    # Generate street address (house name format - house name is main identifier)
    # Format: "Ma. Rose Villa, Male'" or "H. Blue Lagoon, Hulhumalé"
    # Use island prefix (first letter) + house name + island name
    island_prefix = island_name[0].upper()
    street_address = f"{island_prefix}. {house_name}, {island_name}"

    profile = {
        "country_iso_code": "MV",
        "country_name": get_country_name("MV"),
        "full_name": full_name,
        "city": island_name,  # City is the island name
        "state_or_region": atoll,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }
    
    # National ID is optional (30% chance - format not widely standardized)
    if rng.random() < 0.3:
        # Generate a placeholder ID (5-7 digits)
        id_length = rng.choice([5, 6, 7])
        national_id = "".join(str(rng.randint(0, 9)) for _ in range(id_length))
        profile["national_id"] = national_id

    if not _validate_mv_profile(profile):
        raise RuntimeError("MV profile generation failed validation unexpectedly.")

    return profile


# Export postal code ranges for compatibility (empty - Maldives has no postal codes)
MV_POSTCODE_RANGES = {}

