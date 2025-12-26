"""
Malawi (MW) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing regions/districts/cities/streets)
- City/Street -> postal code (Malawi has NO standard personal postal code - optional)
- Soft street validation (allows landmark-based address)
- Deterministic via seed (same seed => same output)

NOTE: Malawi is "address-light, phone-centric" market:
- Phone rules are country-specific (+265, mobile prefixes 8 or 9, no leading 0 after +265)
- Address format is not standardized (landmark-based, street/house numbers not common)
- Name is English/African style (1-4 words, may have middle name)
- Postal code does NOT exist for personal use (optional/nullable)
- National ID exists but not fully universal (optional, no standard format)
"""
import random
from typing import Dict, Any, Optional
from datetime import date

from .base import get_country_name


# Malawi administrative hierarchy (Region -> District -> Town/Area)
# Malawi has NO standard personal postal code system - postal_code is optional
MW_ADMIN: Dict[str, Dict[str, Any]] = {
    "Northern Region": {
        "districts": {
            "Mzuzu": {
                "City Center": None,
                "Area 1": None,
            },
            "Karonga": {
                "City Center": None,
            },
        },
    },
    "Central Region": {
        "districts": {
            "Lilongwe": {
                "Area 25": None,
                "Area 3": None,
                "City Center": None,
                "Kamuzu Central Hospital": None,
            },
            "Kasungu": {
                "City Center": None,
            },
        },
    },
    "Southern Region": {
        "districts": {
            "Blantyre": {
                "Chilomoni Township": None,
                "City Center": None,
                "Ndirande": None,
            },
            "Zomba": {
                "City Center": None,
                "University Area": None,
            },
            "Mangochi": {
                "City Center": None,
            },
        },
    },
}

# Malawian names dataset (English/African style: 1-4 words, may have middle name)
MW_NAMES = {
    "male": [
        "John", "James", "Michael", "David", "Robert", "William", "Richard", "Joseph", "Thomas", "Charles",
        "Christopher", "Daniel", "Matthew", "Anthony", "Mark", "Donald", "Steven", "Paul", "Andrew", "Joshua",
        "Kenneth", "Kevin", "Brian", "George", "Edward", "Ronald", "Timothy", "Jason", "Jeffrey", "Ryan",
        "Chimwemwe", "Kondwani", "Mphatso", "Tawonga", "Dalitso", "Chisomo", "Lusungu", "Mwayi", "Thokozani", "Mphatso",
    ],
    "female": [
        "Mary", "Patricia", "Jennifer", "Linda", "Elizabeth", "Barbara", "Susan", "Jessica", "Sarah", "Karen",
        "Nancy", "Lisa", "Betty", "Margaret", "Sandra", "Ashley", "Kimberly", "Emily", "Donna", "Michelle",
        "Dorothy", "Carol", "Amanda", "Melissa", "Deborah", "Stephanie", "Rebecca", "Sharon", "Laura", "Cynthia",
        "Chisomo", "Tiyamike", "Mphatso", "Lusungu", "Mwayi", "Thokozani", "Dalitso", "Tawonga", "Kondwani", "Chimwemwe",
    ],
    "last": [
        "Banda", "Mutharika", "Chilima", "Chakwera", "Mutharika", "Muluzi", "Mutharika", "Banda", "Chilima", "Chakwera",
        "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez",
    ],
}

# Malawi mobile phone format: +265 + 8 or 9 + 8 digits = 9 digits total
# Domestic: 09XXXXXXXX or 08XXXXXXXX (9 digits starting with 09 or 08)
# International: +2659XXXXXXXX or +2658XXXXXXXX (9 digits after +265, NO leading 0 after +265)
# Mobile prefixes: 8 or 9 (after +265)
# Common prefixes: 099, 098, 088, 077 (but format is +2659... or +2658...)
# Common mistake: +26509... (extra 0) - should be +2659...


def _generate_mw_phone(rng: random.Random) -> str:
    """Generate Malawi phone number: +265 + mobile prefix (8 or 9) + 8 digits = 9 digits after +265"""
    # Format: +265 + mobile prefix (8 or 9) + 8 digits = 9 digits total after +265
    # Mobile prefix: 8 or 9 (after +265)
    mobile_digit = rng.choice(["8", "9"])
    # Generate 8 digits (total 9 digits after mobile prefix)
    rest = "".join(str(rng.randint(0, 9)) for _ in range(8))
    return f"+265{mobile_digit}{rest}"


def _generate_mw_name(rng: random.Random, gender: str) -> str:
    """Generate Malawian name - English/African style: 1-4 words, may have middle name"""
    first = rng.choice(MW_NAMES["male"] if gender == "male" else MW_NAMES["female"])
    
    # 25% chance of single word name
    if rng.random() < 0.25:
        return first
    
    # 30% chance of first + last name (2 words)
    if rng.random() < 0.55:
        last = rng.choice(MW_NAMES["last"])
        return f"{first} {last}"
    
    # 45% chance of first + middle + last (3-4 words)
    # Common pattern: first + middle + last
    middle = rng.choice(MW_NAMES["male"] if gender == "male" else MW_NAMES["female"])
    last = rng.choice(MW_NAMES["last"])
    return f"{first} {middle} {last}"


def _generate_mw_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _validate_mw_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for MW profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Malawi standards:
    - Full Name: Latin letters + spaces, 2-80 characters (1-4 words allowed, may have middle name)
    - Region/District: Must be in MW_ADMIN (Malawi uses "Region" or "District" not "State")
    - City: Must belong to region/district (Town/District)
    - Postal Code: OPTIONAL (Malawi has NO standard personal postal code system)
      Accept: "", "0000", "00000", "N/A", "NA", or any placeholder
    - Phone: +2659XXXXXXXX or +2658XXXXXXXX (9 digits after +265, mobile starts with 8 or 9, NO leading 0 after +265)
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18
    - Street: Soft validation, allows landmark-based address, street/house numbers not common
    - National ID: Optional field (exists but not fully universal, no standard format)
    
    NOTE: Malawi is "address-light, phone-centric" market:
    - Phone: Common mistake is +26509... (extra 0) - should be +2659...
    - Address: Landmark-based, street/house numbers not common, don't hard-validate content
    - Name: English/African style (1-4 words), don't require middle/last name
    - Postal Code: Does NOT exist for personal use - must be optional/nullable
    - National ID: Exists but not fully universal, treat as optional free-text
    """
    import re
    from datetime import datetime, date
    
    # Rule 1: Full Name - Latin letters + spaces, 2-80 characters
    # IMPORTANT: English/African style - 1-4 words allowed, may have middle name
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 80:
        return False
    
    # Regex: Only Latin letters and spaces (no diacritics, no numbers)
    if not re.match(r'^[A-Za-z\s]{2,80}$', full_name):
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
    first = name_parts[0]
    if gender in {"male", "other"}:
        if first not in MW_NAMES["male"]:
            return False
    elif gender == "female":
        if first not in MW_NAMES["female"]:
            return False
    
    # Rule 3: Region/District exists - Malawi uses "Region" or "District" not "State"
    region_or_district = str(profile.get("state_or_region", "")).strip()
    if region_or_district not in MW_ADMIN:
        return False
    
    # Rule 4: City exists in region/district
    city = str(profile.get("city", "")).strip()
    region_data = MW_ADMIN[region_or_district]
    if city not in region_data["districts"]:
        return False
    
    # Rule 5: Postal Code - OPTIONAL (Malawi has NO standard personal postal code)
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
    # Malawi addresses are landmark-based, street/house numbers not common
    # Format examples:
    # - "Area 25, Near Kamuzu Central Hospital" (area + landmark)
    # - "Chilomoni Township" (township/area)
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 3:
        return False
    
    # Basic format check: must contain some letters and be reasonable length
    # Allow Latin letters, numbers, spaces, commas, etc.
    if not re.match(r'^[A-Za-z0-9\s/.,-]{3,200}$', street_address):
        return False
    
    # Rule 7: Phone - Must be +2659XXXXXXXX or +2658XXXXXXXX (9 digits after +265)
    # CRITICAL: NO leading 0 after +265 (common mistake: +26509... should be +2659...)
    phone = str(profile.get("phone", "")).strip()
    
    # Normalize: Remove 00265 prefix if present (convert to +265)
    if phone.startswith("00265"):
        phone = "+265" + phone[5:]
    
    if not phone.startswith("+265"):
        return False
    
    # Extract digits after +265
    phone_digits = phone[4:].replace(" ", "").replace("-", "")
    
    # Must be 9 digits total after +265
    if len(phone_digits) != 9 or not phone_digits.isdigit():
        return False
    
    # First digit after +265 must be 8 or 9 (mobile prefix)
    # CRITICAL: Must NOT start with 0 (common mistake: +26509...)
    if phone_digits[0] not in ["8", "9"]:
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
    # Malawi has National Registration ID but not fully universal
    # If provided, treat as free-text, no regex validation
    national_id = profile.get("national_id", "").strip() if profile.get("national_id") else ""
    # No validation for national_id - it's optional and not standardized
    
    return True


def generate_mw_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    region = rng.choice(list(MW_ADMIN.keys()))
    region_data = MW_ADMIN[region]

    district = rng.choice(list(region_data["districts"].keys()))
    district_data = region_data["districts"][district]

    area = rng.choice(list(district_data.keys()))

    gender = rng.choice(["male", "female"])
    full_name = _generate_mw_name(rng, gender)

    phone = _generate_mw_phone(rng)
    birthday = _generate_mw_dob(rng, 25, 65)
    
    # Postal code: Malawi has NO standard personal postal code
    # 70% chance of empty, 30% chance of placeholder
    if rng.random() < 0.7:
        postal_code = ""
    else:
        postal_code = rng.choice(["0000", "00000", "N/A"])

    # Generate street address (landmark-based, street/house numbers not common)
    landmarks = ["Kamuzu Central Hospital", "City Center", "Main Market", "Hospital", "School", "Church"]
    landmark = rng.choice(landmarks)
    
    if rng.random() < 0.5:
        # 50% chance of area + landmark format
        street_address = f"{area}, Near {landmark}"
    else:
        # 50% chance of area/township format
        street_address = f"{area}"

    profile = {
        "country_iso_code": "MW",
        "country_name": get_country_name("MW"),
        "full_name": full_name,
        "city": district,  # City is the district name
        "state_or_region": region,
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

    if not _validate_mw_profile(profile):
        raise RuntimeError("MW profile generation failed validation unexpectedly.")

    return profile


# Export postal code ranges for compatibility (empty - Malawi has no postal codes)
MW_POSTCODE_RANGES = {}

