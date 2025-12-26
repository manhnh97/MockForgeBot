"""
Malta (MT) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing local councils/towns/streets)
- City/Street -> postal code (AAA NNNN format, mandatory & very reliable, can cross-check Town ↔ ZIP)
- Address allows house name format (very common), street name often starts with Triq
- Deterministic via seed (same seed => same output)

NOTE: Malta is "small EU but with interesting edge-cases" market:
- Phone rules are country-specific (+356, 8 digits after +356, NO trunk 0 after +356)
- Address format allows house name (very common), street name often starts with Triq, address quite standardized thanks to ZIP
- Name is English/Maltese with special characters (ċ ġ għ ħ ż), 2-80 chars, 1-3 words
- Postal code is alphanumeric and mandatory (AAA NNNN format, 3 letters + 4 digits, very reliable, can cross-check Town ↔ ZIP)
- National ID (Maltese ID Number) exists but should not hard-block signup (7 digits + 1 letter, format 1234567M, last letter indicates gender & ID type, optional for basic signup, usually required for KYC)
"""
import random
from typing import Dict, Any, Optional
from datetime import date, datetime

from .base import get_country_name


# Malta administrative hierarchy (Local Council -> Town/Village -> Street + House number/House name)
# Malta postcodes: AAA NNNN format (3 letters + 4 digits), mandatory & very reliable, can cross-check Town ↔ ZIP
MT_ADMIN: Dict[str, Dict[str, Any]] = {
    "Valletta": {
        "postcode_prefix": "VLT",
        "postcode_ranges": [(1110, 1119)],
        "cities": {
            "Valletta": {
                "Triq ir-Repubblika": "VLT 1117",
                "Triq il-Merkanti": "VLT 1111",
                "Triq San Pawl": "VLT 1116",
            },
        },
    },
    "Sliema": {
        "postcode_prefix": "SLM",
        "postcode_ranges": [(3000, 3099)],
        "cities": {
            "Sliema": {
                "Triq il-Kbira": "SLM 3000",
                "Triq Tower Road": "SLM 3001",
                "Triq Manwel Dimech": "SLM 3002",
            },
        },
    },
    "Birkirkara": {
        "postcode_prefix": "BZN",
        "postcode_ranges": [(1130, 1139)],
        "cities": {
            "Birkirkara": {
                "Triq il-Kbira": "BZN 1130",
                "Triq San Ġwann": "BZN 1131",
            },
        },
    },
    "St. Julian's": {
        "postcode_prefix": "STJ",
        "postcode_ranges": [(3100, 3199)],
        "cities": {
            "St. Julian's": {
                "Triq il-Kosta": "STJ 3100",
                "Triq Ball": "STJ 3101",
            },
        },
    },
    "Mosta": {
        "postcode_prefix": "MST",
        "postcode_ranges": [(1200, 1299)],
        "cities": {
            "Mosta": {
                "Triq il-Kbira": "MST 1200",
            },
        },
    },
    "Rabat": {
        "postcode_prefix": "RBT",
        "postcode_ranges": [(1300, 1399)],
        "cities": {
            "Rabat": {
                "Triq il-Kbira": "RBT 1300",
            },
        },
    },
}

# Maltese/English names dataset (with Maltese special characters: ċ ġ għ ħ ż, 1-3 words)
MT_NAMES = {
    "male": [
        "Joseph", "John", "Paul", "Mark", "David", "Michael", "Christopher", "Andrew",
        "Ġużeppi", "Ġwann", "Pawlu", "Marku", "Dawid", "Mikiel", "Kristofru", "Andrija",
        "Mario", "Antonio", "Carmelo", "Salvatore", "Giuseppe",
    ],
    "female": [
        "Marie", "Maria", "Carmel", "Carmela", "Rose", "Anna", "Catherine", "Sarah",
        "Marija", "Karmela", "Rosa", "Anna", "Katarina", "Sara",
        "Francesca", "Giovanna", "Angela", "Lucia",
    ],
    "last": [
        "Borg", "Camilleri", "Vella", "Farrugia", "Galea", "Micallef", "Gauci", "Muscat",
        "Attard", "Spiteri", "Zammit", "Grech", "Bonnici", "Cassar",
        "Ħal Saflieni", "Żammit", "Ġellel", "Ħabib",
    ],
}

# Malta phone format: +356 + 8 digits (no trunk 0)
# There is no strict public mobile prefix rule; both mobile and landline may be acceptable
# for general contact. OTP flows typically prefer mobile but without hard prefix validation.


def _generate_mt_phone(rng: random.Random) -> str:
    """Generate Malta phone number: +356 + 8 digits, first digit after +356 MUST NOT be 0"""
    # Format: +356 + 8 digits (no trunk 0)
    first_digit = str(rng.randint(1, 9))  # no leading 0 after +356
    rest = "".join(str(rng.randint(0, 9)) for _ in range(7))
    return f"+356{first_digit}{rest}"


def _generate_mt_name(rng: random.Random, gender: str) -> str:
    """Generate Maltese/English name - with Maltese special characters (ċ ġ għ ħ ż), 1-3 words"""
    first = rng.choice(MT_NAMES["male"] if gender == "male" else MT_NAMES["female"])
    last = rng.choice(MT_NAMES["last"])
    
    # 20% chance of first + last (2 words)
    if rng.random() < 0.2:
        return f"{first} {last}"
    
    # 60% chance of first + middle + last (3 words)
    if rng.random() < 0.8:
        middle = rng.choice(MT_NAMES["male"] if gender == "male" else MT_NAMES["female"])
        return f"{first} {middle} {last}"
    
    # 20% chance of first + last (2 words) - simple case
    return f"{first} {last}"


def _generate_mt_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _generate_mt_national_id(rng: random.Random, gender: str) -> str:
    """
    Generate Maltese ID Number.
    Format: 7 digits + 1 letter (e.g., 1234567M)
    Last letter indicates gender & ID type
    Common endings: M (male), F (female), A (other/alternative)
    """
    # Generate 7 random digits
    digits = "".join(str(rng.randint(0, 9)) for _ in range(7))
    
    # Last letter indicates gender & ID type
    if gender == "male":
        last_letter = rng.choice(["M", "A"])
    elif gender == "female":
        last_letter = rng.choice(["F", "A"])
    else:
        last_letter = "A"
    
    return f"{digits}{last_letter}"


def _validate_mt_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for MT profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Malta standards:
    - Full Name: English/Maltese with special characters (ċ ġ għ ħ ż), 2-80 characters (flexible: 1-3 words)
    - Local Council: Must be in MT_ADMIN (Malta uses "Local Council" not "State")
    - City: Must belong to local council
    - Postal Code: AAA NNNN format (3 letters + 4 digits), mandatory & very reliable, can cross-check Town ↔ ZIP
    - Phone: +356XXXXXXXX (8 digits after +356, NO trunk 0 after +356)
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18, DOB very accurate (related to ID & KYC)
    - Street: Allow house name format (very common), street name often starts with Triq, address quite standardized
    - National ID (Maltese ID Number): Optional field (7 digits + 1 letter, format 1234567M, last letter indicates gender & ID type)
    
    NOTE: Malta is "small EU but with interesting edge-cases" market:
    - Phone: Common mistake is adding 0 after +356 - should be +356...
    - Address: House name is very common, street name often starts with Triq, don't hard-validate house number requirement
    - Name: Flexible (2-80 chars, 1-3 words), support Maltese special characters (ċ ġ għ ħ ż)
    - Postal Code: Alphanumeric and mandatory (AAA NNNN format, 3 letters + 4 digits, very reliable, can cross-check Town ↔ ZIP)
    - National ID (Maltese ID Number): Exists but should not hard-block signup (7 digits + 1 letter, optional for basic signup, usually required for KYC)
    """
    import re
    from datetime import datetime, date
    
    # Rule 1: Full Name - English/Maltese with special characters, 2-80 characters
    # IMPORTANT: Flexible - can be 1-3 words
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 80:
        return False
    
    # Regex: Latin + Maltese special characters (ĊċĠġGĦgħĦħŻż) + spaces + apostrophes + hyphens
    if not re.match(r'^[A-Za-zĊċĠġGĦgħĦħŻż\s\'-]{2,80}$', full_name):
        return False
    
    # Rule 2: Name can be 1-3 words (flexible, no minimum word count)
    # No validation on word count - Maltese names are flexible
    
    # Rule 3: Local Council exists - Malta uses "Local Council" not "State"
    local_council = str(profile.get("state_or_region", "")).strip()
    if local_council not in MT_ADMIN:
        return False
    
    # Rule 4: City exists in local council
    city = str(profile.get("city", "")).strip()
    local_council_data = MT_ADMIN[local_council]
    if city not in local_council_data["cities"]:
        return False
    
    # Rule 5: Postal Code - AAA NNNN format (3 letters + 4 digits), mandatory & very reliable
    postal_code = str(profile.get("postal_code", "")).strip()
    if not postal_code:
        return False
    
    # Remove spaces for validation (accept both "AAA NNNN" and "AAANNNN")
    postal_code_clean = postal_code.replace(" ", "").upper()
    
    # Must be 7 characters: 3 letters + 4 digits
    if len(postal_code_clean) != 7:
        return False
    
    # Check format: 3 letters + 4 digits
    if not re.match(r'^[A-Z]{3}\d{4}$', postal_code_clean):
        return False
    
    # Extract prefix and number
    prefix = postal_code_clean[0:3]
    number = int(postal_code_clean[3:7])
    
    # Cross-check: postal code prefix must match local council prefix
    if prefix != local_council_data["postcode_prefix"]:
        return False
    
    # Cross-check: postal code number must be in range for the local council
    postal_code_valid = False
    for postcode_range in local_council_data["postcode_ranges"]:
        if postcode_range[0] <= number <= postcode_range[1]:
            postal_code_valid = True
            break
    
    if not postal_code_valid:
        return False
    
    # Rule 6: Street - Allow house name format (very common), street name often starts with Triq
    # Malta addresses are quite standardized thanks to ZIP
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 3:
        return False
    
    # Basic format check: must contain some letters and be reasonable length
    # Allow Latin + Maltese special characters, numbers, spaces, commas, periods, etc.
    if not re.match(r'^[A-Za-zĊċĠġGĦgħĦħŻż0-9\s/.,-]{3,200}$', street_address):
        return False
    
    # Rule 7: Phone - Must be +356XXXXXXXX (8 digits after +356)
    # CRITICAL: NO leading 0 after +356 (common mistake: adding 0 after +356)
    phone = str(profile.get("phone", "")).strip()
    
    # Normalize: Remove 00356 prefix if present (convert to +356)
    if phone.startswith("00356"):
        phone = "+356" + phone[5:]
    
    if not phone.startswith("+356"):
        return False
    
    # Extract digits after +356
    phone_digits = phone[4:].replace(" ", "").replace("-", "")
    
    # Must be 8 digits total after +356
    if len(phone_digits) != 8 or not phone_digits.isdigit():
        return False
    
    # First digit after +356 must NOT be 0 (common mistake: +3560...)
    if phone_digits[0] == "0":
        return False
    
    # Rule 8: Birthday - ISO format (YYYY-MM-DD), valid date, age ≥18
    # DOB is very accurate (related to ID & KYC)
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
    
    # Rule 9: National ID (Maltese ID Number) - Optional field
    # Format: 7 digits + 1 letter (e.g., 1234567M)
    # Last letter indicates gender & ID type
    national_id = profile.get("national_id", "").strip() if profile.get("national_id") else ""
    if national_id:
        # Must be 8 characters: 7 digits + 1 letter
        if len(national_id) != 8:
            return False
        
        # Check format: 7 digits + 1 letter
        if not re.match(r'^\d{7}[A-Z]$', national_id.upper()):
            return False
    
    return True


def generate_mt_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    local_council = rng.choice(list(MT_ADMIN.keys()))
    local_council_data = MT_ADMIN[local_council]

    city_name = rng.choice(list(local_council_data["cities"].keys()))
    city_data = local_council_data["cities"][city_name]

    street_name = rng.choice(list(city_data.keys()))
    postal_code = city_data[street_name]  # Format: "AAA NNNN"

    gender = rng.choice(["male", "female"])
    birthday = _generate_mt_dob(rng, 25, 65)
    full_name = _generate_mt_name(rng, gender)

    phone = _generate_mt_phone(rng)
    
    # Generate street address (house name is very common, street name often starts with Triq)
    # 50% chance of house name format, 50% chance of house number format
    if rng.random() < 0.5:
        # House name format (very common in Malta)
        house_names = ["Rose Villa", "Blue Lagoon", "Coral House", "Sunset View", "Paradise Villa"]
        house_name = rng.choice(house_names)
        street_address = f"{house_name}\n{street_name}"
    else:
        # House number format
        house_number = rng.randint(1, 200)
        street_address = f"{house_number} {street_name}"

    profile = {
        "country_iso_code": "MT",
        "country_name": get_country_name("MT"),
        "full_name": full_name,
        "city": city_name,
        "state_or_region": local_council,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }
    
    # National ID (Maltese ID Number) is optional (40% chance - should not hard-block signup)
    if rng.random() < 0.4:
        national_id = _generate_mt_national_id(rng, gender)
        profile["national_id"] = national_id

    if not _validate_mt_profile(profile):
        raise RuntimeError("MT profile generation failed validation unexpectedly.")

    return profile


# Export postal code ranges for compatibility
MT_POSTCODE_RANGES = {}
for local_council_data in MT_ADMIN.values():
    for postcode_range in local_council_data["postcode_ranges"]:
        MT_POSTCODE_RANGES[postcode_range[0]] = postcode_range[1]

