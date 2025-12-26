"""
Bermuda (BM) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing parishes/cities/streets)
- City/Street -> exact postal code (alphanumeric format AA NN)
- Exact street match (no substring)
- Deterministic via seed (same seed => same output)

NOTE: Bermuda is "NANP but NOT US" market:
- Phone rules are NANP but with specific area code 441 (+1 441 + 7 digits)
- Address format allows house names (very common, not just house numbers)
- Postal code is alphanumeric (AA NN format), can cross-check Parish ↔ postcode prefix
- Name is UK/Caribbean style (1-3 words, may have middle name)
"""
import random
from typing import Dict, Any, Optional
from datetime import date

from .base import get_country_name


# Bermuda administrative hierarchy (Parish -> City/Area -> Streets with postal codes)
# Bermuda postal codes: Alphanumeric format AA NN (e.g., HM 12, DV 04, GE 05)
# Postcode prefix maps to Parish:
# HM = Hamilton, DV = Devonshire, GE = St. George's, PG = Paget, WK = Warwick, etc.
BM_ADMIN: Dict[str, Dict[str, Any]] = {
    "Hamilton": {
        "postcode_prefix": "HM",
        "cities": {
            "Hamilton": {
                "Front Street": "HM 12",
                "Reid Street": "HM 12",
                "Parliament Street": "HM 12",
            },
        },
    },
    "St. George's": {
        "postcode_prefix": "GE",
        "cities": {
            "St. George's": {
                "King's Square": "GE 05",
                "Water Street": "GE 05",
            },
        },
    },
    "Paget": {
        "postcode_prefix": "PG",
        "cities": {
            "Paget": {
                "South Road": "PG 04",
                "Middle Road": "PG 04",
            },
        },
    },
    "Warwick": {
        "postcode_prefix": "WK",
        "cities": {
            "Warwick": {
                "South Road": "WK 03",
                "Middle Road": "WK 03",
            },
        },
    },
    "Devonshire": {
        "postcode_prefix": "DV",
        "cities": {
            "Devonshire": {
                "Middle Road": "DV 04",
                "North Shore Road": "DV 04",
            },
        },
    },
    "Pembroke": {
        "postcode_prefix": "PB",
        "cities": {
            "Pembroke": {
                "North Shore Road": "PB 06",
                "Middle Road": "PB 06",
            },
        },
    },
    "Smith's": {
        "postcode_prefix": "SM",
        "cities": {
            "Smith's": {
                "Middle Road": "SM 07",
            },
        },
    },
    "Sandys": {
        "postcode_prefix": "SY",
        "cities": {
            "Sandys": {
                "Somerset Road": "SY 08",
            },
        },
    },
    "Southampton": {
        "postcode_prefix": "SH",
        "cities": {
            "Southampton": {
                "South Road": "SH 09",
            },
        },
    },
}

# Bermudian names dataset (UK/Caribbean style: 1-3 words, may have middle name)
BM_NAMES = {
    "male": [
        "James", "John", "Robert", "Michael", "William", "David", "Richard", "Joseph", "Thomas", "Charles",
        "Christopher", "Daniel", "Matthew", "Anthony", "Mark", "Donald", "Steven", "Paul", "Andrew", "Joshua",
        "Kenneth", "Kevin", "Brian", "George", "Edward", "Ronald", "Timothy", "Jason", "Jeffrey", "Ryan",
    ],
    "female": [
        "Mary", "Patricia", "Jennifer", "Linda", "Elizabeth", "Barbara", "Susan", "Jessica", "Sarah", "Karen",
        "Nancy", "Lisa", "Betty", "Margaret", "Sandra", "Ashley", "Kimberly", "Emily", "Donna", "Michelle",
        "Dorothy", "Carol", "Amanda", "Melissa", "Deborah", "Stephanie", "Rebecca", "Sharon", "Laura", "Cynthia",
    ],
    "last": [
        "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez",
        "Hernandez", "Lopez", "Wilson", "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin", "Lee",
        "Thompson", "White", "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson", "Walker", "Young",
    ],
}

# Bermuda phone format: +1 441 + 7 digits = 10 digits after +1
# NANP but with specific area code 441
# Format: +1441 + 7 digits = 10 digits total after +1


def _generate_bm_phone(rng: random.Random) -> str:
    """Generate Bermuda phone number: +1 441 + 7 digits (NANP with area code 441)"""
    # Format: +1 441 + 7 digits = 10 digits total after +1
    # Area code is always 441 for Bermuda
    area_code = "441"
    # Generate 7 digits (total 10 digits after +1)
    rest = "".join(str(rng.randint(0, 9)) for _ in range(7))
    return f"+1{area_code}{rest}"


def _generate_bm_name(rng: random.Random, gender: str) -> str:
    """Generate Bermudian name - UK/Caribbean style: 1-3 words, may have middle name"""
    first = rng.choice(BM_NAMES["male"] if gender == "male" else BM_NAMES["female"])
    
    # 20% chance of single word name
    if rng.random() < 0.2:
        return first
    
    # 40% chance of first + last name (2 words)
    if rng.random() < 0.6:
        last = rng.choice(BM_NAMES["last"])
        return f"{first} {last}"
    
    # 40% chance of first + middle + last (3 words)
    middle = rng.choice(BM_NAMES["male"] if gender == "male" else BM_NAMES["female"])
    last = rng.choice(BM_NAMES["last"])
    return f"{first} {middle} {last}"


def _generate_bm_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _validate_bm_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for BM profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Bermuda standards:
    - Full Name: Latin letters + spaces, 2-80 characters (1-3 words allowed, may have middle name)
    - Parish: Must be in BM_ADMIN (Bermuda uses "Parish" not "State")
    - City: Must belong to parish (City/Area)
    - Postal Code: Alphanumeric format AA NN (e.g., HM 12, DV 04), can cross-check Parish ↔ postcode prefix
    - Phone: +1 441 + 7 digits = 10 digits after +1 (NANP with area code 441)
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18
    - Street: Soft validation, allows house name (very common, not just house numbers)
    - National ID: Optional field (no mandatory National ID)
    
    NOTE: Bermuda is "NANP but NOT US" market:
    - Phone: Uses +1 but with specific area code 441 (not US area codes)
    - Address: House names are very common (not just house numbers)
    - Postal Code: Alphanumeric format (AA NN), not numeric like US/UK
    - Name: UK/Caribbean style (1-3 words, may have middle name)
    """
    import re
    from datetime import datetime, date
    
    # Rule 1: Full Name - Latin letters + spaces, 2-80 characters
    # IMPORTANT: UK/Caribbean style - 1-3 words allowed, may have middle name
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
        if first not in BM_NAMES["male"]:
            return False
    elif gender == "female":
        if first not in BM_NAMES["female"]:
            return False
    
    # Rule 3: Parish exists - Bermuda uses "Parish" not "State"
    parish = str(profile.get("state_or_region", "")).strip()
    if parish not in BM_ADMIN:
        return False
    
    # Rule 4: City exists in parish
    city = str(profile.get("city", "")).strip()
    if city not in BM_ADMIN[parish]["cities"]:
        return False
    
    city_data = BM_ADMIN[parish]["cities"][city]
    
    # Rule 5: Postal Code - Must be alphanumeric format AA NN
    # Format: 2 letters + space (optional) + 2 digits
    # Can cross-check Parish ↔ postcode prefix
    postal_code = str(profile.get("postal_code", "")).strip()
    # Remove space for validation
    postal_clean = postal_code.replace(" ", "").upper()
    
    if len(postal_clean) != 4:
        return False
    
    if not (postal_clean[:2].isalpha() and postal_clean[2:].isdigit()):
        return False
    
    # Cross-check: Postcode prefix must match parish
    expected_prefix = BM_ADMIN[parish]["postcode_prefix"]
    if postal_clean[:2] != expected_prefix:
        return False
    
    # Rule 6: Street - Soft validation (allows house name, not just house numbers)
    # Bermuda addresses often use house names (e.g., "Rose Cottage")
    # Format examples:
    # - "Rose Cottage, South Road" (house name)
    # - "12 Harbour Road" (house number)
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address:
        return False
    
    # Extract street name: remove house name/number if present
    # Format: "House Name, Street Name" or "Number Street Name"
    parts = street_address.replace(",", " ").split()
    if len(parts) < 1:
        return False
    
    # If first part is a number, skip it; otherwise use all parts
    if parts[0].isdigit():
        street_name = " ".join(parts[1:]) if len(parts) > 1 else ""
    else:
        # Could be house name or street name
        # Try to find street name in city data
        street_name = " ".join(parts)
    
    # Check if street name matches city data (exact match)
    if street_name and street_name in city_data:
        # Postal code must match street
        expected_postcode = city_data[street_name]
        if postal_code.upper().replace(" ", "") != expected_postcode.replace(" ", "").upper():
            return False
    
    # Rule 7: Phone - Must be +1 441 + 7 digits = 10 digits after +1
    # CRITICAL: Bermuda uses NANP but with specific area code 441 (not US area codes)
    phone = str(profile.get("phone", "")).strip()
    
    if not phone.startswith("+1"):
        return False
    
    # Extract digits after +1
    phone_digits = phone[2:].replace(" ", "").replace("-", "").replace("(", "").replace(")", "")
    
    # Must be 10 digits total after +1
    if len(phone_digits) != 10 or not phone_digits.isdigit():
        return False
    
    # First 3 digits must be 441 (Bermuda area code)
    if phone_digits[:3] != "441":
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
    # Bermuda has no mandatory National ID
    # If provided, treat as free-text, no regex validation
    national_id = profile.get("national_id", "").strip() if profile.get("national_id") else ""
    # No validation for national_id - it's optional
    
    return True


def generate_bm_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    parish = rng.choice(list(BM_ADMIN.keys()))
    parish_data = BM_ADMIN[parish]

    city = rng.choice(list(parish_data["cities"].keys()))
    city_data = parish_data["cities"][city]

    street_name = rng.choice(list(city_data.keys()))
    postal_code = city_data[street_name]

    gender = rng.choice(["male", "female"])
    full_name = _generate_bm_name(rng, gender)

    phone = _generate_bm_phone(rng)
    birthday = _generate_bm_dob(rng, 25, 65)

    # Generate street address (may include house name or house number)
    house_names = ["Rose Cottage", "Sea View", "Sunset Villa", "Ocean Breeze", "Palm House", "Coral Reef"]
    
    if rng.random() < 0.5:
        # 50% chance of house name format (very common in Bermuda)
        house_name = rng.choice(house_names)
        street_address = f"{house_name}, {street_name}"
    else:
        # 50% chance of house number format
        house_number = rng.randint(1, 999)
        street_address = f"{house_number} {street_name}"

    profile = {
        "country_iso_code": "BM",
        "country_name": get_country_name("BM"),
        "full_name": full_name,
        "city": city,
        "state_or_region": parish,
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

    if not _validate_bm_profile(profile):
        raise RuntimeError("BM profile generation failed validation unexpectedly.")

    return profile


# Export postal code ranges for compatibility
BM_POSTCODE_RANGES = {
    parish: [(data["postcode_prefix"], data["postcode_prefix"])]
    for parish, data in BM_ADMIN.items()
}

