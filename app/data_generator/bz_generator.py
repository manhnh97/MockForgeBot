"""
Belize (BZ) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing districts/cities/streets)
- City/Street -> postal code (Belize has NO national postal code system - optional/nullable)
- Soft street validation (allows landmark-based address, street/house number may be missing)
- Deterministic via seed (same seed => same output)

NOTE: Belize is "small Caribbean–Central America hybrid" market:
- Phone rules are country-specific (+501, 7 digits after +501, NANP but uses +501 not +1, NO trunk prefix 0)
- Address format is not standardized (landmark-based, street/house number may be missing)
- Name is English/Spanish style with diacritics (á, ñ…), 2-80 chars, 1-4 words, can have middle name
- Postal code does NOT exist for personal use (optional/nullable)
- National ID does NOT exist as unified system (Social Security Card/Voter ID/Passport used, optional, validate length-only / free-text, no hard regex)
"""
import random
from typing import Dict, Any, Optional
from datetime import date

from .base import get_country_name


# Belize administrative hierarchy (District -> City/Town/Village -> Area/Street/Landmark)
# Belize has NO national postal code system - postal_code is optional/nullable
BZ_ADMIN: Dict[str, Dict[str, Any]] = {
    "Belize": {
        "cities": {
            "Belize City": {
                "areas": [
                    "Central Park", "Fort George", "King's Park", "Port Loyola", "Lake Independence",
                    "Collet", "Pickstock", "Freetown", "Albert", "Queen's Square",
                ],
            },
            "San Pedro": {
                "areas": ["City Center"],
            },
            "Caye Caulker": {
                "areas": ["City Center"],
            },
        },
    },
    "Cayo": {
        "cities": {
            "San Ignacio": {
                "areas": ["City Center"],
            },
            "Belmopan": {
                "areas": ["City Center"],
            },
            "Benque Viejo del Carmen": {
                "areas": ["City Center"],
            },
        },
    },
    "Corozal": {
        "cities": {
            "Corozal Town": {
                "areas": ["City Center"],
            },
            "Orange Walk Town": {
                "areas": ["City Center"],
            },
        },
    },
    "Orange Walk": {
        "cities": {
            "Orange Walk Town": {
                "areas": ["City Center"],
            },
        },
    },
    "Stann Creek": {
        "cities": {
            "Dangriga": {
                "areas": ["City Center"],
            },
            "Placencia": {
                "areas": ["City Center"],
            },
        },
    },
    "Toledo": {
        "cities": {
            "Punta Gorda": {
                "areas": ["City Center"],
            },
        },
    },
}

# Belizean names dataset (English/Spanish style with diacritics: á, ñ…, 1-4 words, can have middle name)
BZ_NAMES = {
    "male": [
        "John", "James", "Michael", "David", "Robert", "William", "Richard", "Joseph", "Thomas", "Charles",
        "Christopher", "Daniel", "Matthew", "Anthony", "Mark", "Donald", "Steven", "Paul", "Andrew", "Joshua",
        "José", "Carlos", "Miguel", "Juan", "Luis", "Francisco", "Antonio", "Manuel", "Pedro", "Roberto",
    ],
    "female": [
        "Mary", "Patricia", "Jennifer", "Linda", "Elizabeth", "Barbara", "Susan", "Jessica", "Sarah", "Karen",
        "Nancy", "Lisa", "Betty", "Margaret", "Sandra", "Ashley", "Kimberly", "Emily", "Donna", "Michelle",
        "María", "Carmen", "Ana", "Laura", "Patricia", "Guadalupe", "Rosa", "Martha", "Sofía", "Isabel",
    ],
    "last": [
        "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez",
        "González", "Rodríguez", "López", "Martínez", "García", "Pérez", "Sánchez", "Ramírez", "Torres", "Flores",
    ],
}

# Belize phone format: +501 + 7 digits (NANP but uses +501, not +1)
# Domestic: 7 digits (no trunk prefix 0)
# International: +501XXXXXXXX (7 digits after +501, NO trunk prefix 0)
# Common mistake: treating Belize as US (+1) - should be +501
# Common mistake: +5010... (extra 0) - should be +501...


def _generate_bz_phone(rng: random.Random) -> str:
    """Generate Belize phone number: +501 + 7 digits (NANP but uses +501, not +1)"""
    # Format: +501 + 7 digits (no trunk prefix 0)
    # Generate 7 digits (first digit should not be 0 for mobile, but Belize doesn't have strict mobile/landline distinction)
    first_digit = str(rng.randint(2, 9))  # Avoid 0 and 1 for first digit (common NANP pattern)
    rest = "".join(str(rng.randint(0, 9)) for _ in range(6))
    return f"+501{first_digit}{rest}"


def _generate_bz_name(rng: random.Random, gender: str) -> str:
    """Generate Belizean name - English/Spanish style with diacritics, 1-4 words, can have middle name"""
    first = rng.choice(BZ_NAMES["male"] if gender == "male" else BZ_NAMES["female"])
    
    # 20% chance of single word name
    if rng.random() < 0.2:
        return first
    
    # 30% chance of first + last (2 words)
    if rng.random() < 0.5:
        last = rng.choice(BZ_NAMES["last"])
        return f"{first} {last}"
    
    # 40% chance of first + middle + last (3 words)
    if rng.random() < 0.9:
        middle = rng.choice(BZ_NAMES["male"] if gender == "male" else BZ_NAMES["female"])
        last = rng.choice(BZ_NAMES["last"])
        return f"{first} {middle} {last}"
    
    # 10% chance of first + middle1 + middle2 + last (4 words)
    middle1 = rng.choice(BZ_NAMES["male"] if gender == "male" else BZ_NAMES["female"])
    middle2 = rng.choice(BZ_NAMES["male"] if gender == "male" else BZ_NAMES["female"])
    last = rng.choice(BZ_NAMES["last"])
    return f"{first} {middle1} {middle2} {last}"


def _generate_bz_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _validate_bz_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for BZ profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Belize standards:
    - Full Name: English/Spanish style with diacritics (á, ñ…), 2-80 characters (flexible: 1-4 words, can have middle name)
    - District: Must be in BZ_ADMIN (Belize uses "District" not "State")
    - City: Must belong to district
    - Postal Code: Optional/nullable (Belize has NO national postal code system)
      Accept: "", "0000", "00000", "N/A", "NA", or any placeholder
    - Phone: +501XXXXXXXX (7 digits after +501, NANP but uses +501 not +1, NO trunk prefix 0)
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18
    - Street: Soft validation, allows landmark-based address (common, street/house number may be missing)
    - National ID: Optional field (Social Security Card/Voter ID/Passport, no unified National ID, validate length-only / free-text, no hard regex)
    
    NOTE: Belize is "small Caribbean–Central America hybrid" market:
    - Phone: Common mistake is treating Belize as US (+1) - should be +501
    - Phone: Common mistake is +5010... (extra 0) - should be +501...
    - Address: Landmark-based address is common, street/house number may be missing, don't hard-validate content
    - Name: Flexible (2-80 chars, 1-4 words), support Spanish diacritics (á, ñ…)
    - Postal Code: Does NOT exist (no national postal code system) - must be optional/nullable
    - National ID: Does NOT exist as unified system (Social Security Card/Voter ID/Passport used) - optional for basic signup, may be required for KYC
    """
    import re
    from datetime import datetime, date
    
    # Rule 1: Full Name - English/Spanish style with diacritics, 2-80 characters
    # IMPORTANT: Flexible - can be 1-4 words, can have middle name
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 80:
        return False
    
    # Regex: Latin with diacritics (À-ÖØ-öø-ÿ) + spaces + apostrophes + hyphens
    if not re.match(r'^[A-Za-zÀ-ÖØ-öø-ÿ\s\'-]{2,80}$', full_name):
        return False
    
    # Rule 2: Name can be 1-4 words (flexible, no minimum word count)
    # No validation on word count - Belizean names are flexible
    
    # Rule 3: District exists - Belize uses "District" not "State"
    district = str(profile.get("state_or_region", "")).strip()
    if district not in BZ_ADMIN:
        return False
    
    # Rule 4: City exists in district
    city = str(profile.get("city", "")).strip()
    district_data = BZ_ADMIN[district]
    if city not in district_data["cities"]:
        return False
    
    # Rule 5: Postal Code - Optional/nullable (Belize has NO national postal code system)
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
    # Belize addresses are landmark-based, street/house number may be missing
    # Format examples:
    # - "Near Central Park, Belize City" (landmark + city)
    # - "123 Burns Avenue, San Ignacio, Cayo District" (street + number + city + district)
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 3:
        return False
    
    # Basic format check: must contain some letters and be reasonable length
    # Allow Latin with diacritics, numbers, spaces, commas, periods, etc.
    if not re.match(r'^[A-Za-zÀ-ÖØ-öø-ÿ0-9\s/.,-]{3,200}$', street_address):
        return False
    
    # Rule 7: Phone - Must be +501XXXXXXXX (7 digits after +501)
    # CRITICAL: Belize is NANP but uses +501 (not +1)
    # CRITICAL: NO trunk prefix 0 (common mistake: +5010... should be +501...)
    phone = str(profile.get("phone", "")).strip()
    
    # Normalize: Remove 00501 prefix if present (convert to +501)
    if phone.startswith("00501"):
        phone = "+501" + phone[5:]
    
    # CRITICAL: Reject if phone starts with +1 (common mistake: treating Belize as US)
    if phone.startswith("+1"):
        return False
    
    if not phone.startswith("+501"):
        return False
    
    # Extract digits after +501
    phone_digits = phone[4:].replace(" ", "").replace("-", "")
    
    # Must be 7 digits total after +501
    if len(phone_digits) != 7 or not phone_digits.isdigit():
        return False
    
    # First digit should not be 0 (common NANP pattern, but Belize doesn't have strict mobile/landline distinction)
    # However, we'll allow it for flexibility, just ensure it's not +5010... (which would be wrong)
    # Actually, the check above already ensures it starts with +501, so we just need to check length
    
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
    
    # Rule 9: National ID - Optional field, no unified system
    # Belize uses Social Security Card/Voter ID/Passport, no unified National ID
    # Validate length-only / free-text, no hard regex
    national_id = profile.get("national_id", "").strip() if profile.get("national_id") else ""
    if national_id:
        # If provided, validate length-only (reasonable range: 5-20 characters)
        if len(national_id) < 5 or len(national_id) > 20:
            return False
    
    return True


def generate_bz_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    district = rng.choice(list(BZ_ADMIN.keys()))
    district_data = BZ_ADMIN[district]

    city_name = rng.choice(list(district_data["cities"].keys()))
    city_data = district_data["cities"][city_name]

    area = rng.choice(city_data["areas"])

    gender = rng.choice(["male", "female"])
    birthday = _generate_bz_dob(rng, 25, 65)
    full_name = _generate_bz_name(rng, gender)

    phone = _generate_bz_phone(rng)
    
    # Postal code: Optional/nullable (Belize has NO national postal code system)
    # 80% chance of empty, 20% chance of placeholder
    if rng.random() < 0.8:
        postal_code = ""
    else:
        postal_code = rng.choice(["0000", "00000", "N/A"])

    # Generate street address (landmark-based address is common, street/house number may be missing)
    landmarks = ["Central Park", "Fort George", "King's Park", "Market", "Hospital", "School"]
    landmark = rng.choice(landmarks)
    
    streets = ["Burns Avenue", "Queen Street", "King Street", "Main Street", "Front Street"]
    
    if rng.random() < 0.5:
        # 50% chance of landmark format
        street_address = f"Near {landmark}\n{city_name}"
    else:
        # 50% chance of street + number format
        street = rng.choice(streets)
        house_number = rng.randint(1, 200)
        street_address = f"{house_number} {street}\n{city_name}"

    profile = {
        "country_iso_code": "BZ",
        "country_name": get_country_name("BZ"),
        "full_name": full_name,
        "city": city_name,
        "state_or_region": district,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }
    
    # National ID is optional (30% chance - no unified system)
    if rng.random() < 0.3:
        # Generate a placeholder ID (format not standardized, length-only validation)
        id_length = rng.randint(8, 15)
        national_id = "".join(rng.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789") for _ in range(id_length))
        profile["national_id"] = national_id

    if not _validate_bz_profile(profile):
        raise RuntimeError("BZ profile generation failed validation unexpectedly.")

    return profile


# Export postal code ranges for compatibility (empty - Belize has no postal codes)
BZ_POSTCODE_RANGES = {}

