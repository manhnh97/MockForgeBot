"""
Oman (OM) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing governorates/cities/streets)
- City/Street -> postal code (Oman has NO personal postal code - optional)
- Soft street validation (allows landmark-based address)
- Deterministic via seed (same seed => same output)

NOTE: Oman is "Middle East light" market:
- Phone rules are clear (+9689, no leading 0 after +968)
- Postal code is not important (no personal postal code, use PO Box or 3-digit area code)
- Address format is not standardized (landmark-based, house numbers not common)
- Name supports both Latin and Arabic script
"""
import random
from typing import Dict, Any, Optional
from datetime import date

from .base import get_country_name


# Oman administrative hierarchy (Governorate -> Wilayat (City) -> Areas)
# Oman has NO personal postal code system - postal_code is optional (3-digit area code or PO Box)
OM_ADMIN: Dict[str, Dict[str, Any]] = {
    "Muscat": {
        "cities": {
            "Muscat": {
                "Al Khuwair": None,
                "Bawshar": None,
                "Ruwi": None,
                "Qurum": None,
            },
        },
    },
    "Dhofar": {
        "cities": {
            "Salalah": {
                "Al Haffa": None,
                "City Center": None,
            },
        },
    },
    "Al Batinah North": {
        "cities": {
            "Sohar": {
                "City Center": None,
                "Al Buraimi": None,
            },
        },
    },
    "Al Batinah South": {
        "cities": {
            "Barka": {
                "City Center": None,
            },
        },
    },
    "Al Dakhiliyah": {
        "cities": {
            "Nizwa": {
                "Old City": None,
                "City Center": None,
            },
        },
    },
    "Al Sharqiyah North": {
        "cities": {
            "Ibra": {
                "City Center": None,
            },
        },
    },
    "Al Sharqiyah South": {
        "cities": {
            "Sur": {
                "City Center": None,
            },
        },
    },
    "Al Dhahirah": {
        "cities": {
            "Ibri": {
                "City Center": None,
            },
        },
    },
    "Musandam": {
        "cities": {
            "Khasab": {
                "City Center": None,
            },
        },
    },
}

# Omani names dataset (very flexible: 2-4 words, supports Latin and Arabic script)
# Common Omani names (Latin transliteration)
OM_NAMES = {
    "male": [
        "Mohammed", "Ahmed", "Ali", "Hassan", "Hussain", "Omar", "Yusuf", "Ibrahim", "Hamid", "Karim",
        "Rashid", "Nasir", "Farid", "Sami", "Tariq", "Zahir", "Bashir", "Jamil", "Nadir", "Wali",
        "Said", "Salim", "Khalid", "Sultan", "Qais", "Majid", "Faisal", "Yahya", "Musa", "Ismail",
    ],
    "female": [
        "Fatima", "Ayesha", "Zainab", "Maryam", "Aisha", "Hafsa", "Khadija", "Sana", "Amina", "Zara",
        "Hania", "Mariam", "Aiza", "Hoorain", "Eshaal", "Zunaira", "Hareem", "Anaya", "Zoya", "Hira",
        "Salma", "Layla", "Noor", "Rania", "Lina", "Mona", "Dina", "Rana", "Nada", "Yasmin",
    ],
    # Note: Last names are optional in Oman, may have "Al-" prefix
    "last": [
        "Al-Mazrouei", "Al-Saadi", "Al-Hinai", "Al-Balushi", "Al-Abri", "Al-Rashdi", "Al-Maskari", "Al-Kindi",
        "Al-Said", "Al-Busaidi", "Al-Hashmi", "Al-Maawali", "Al-Zadjali", "Al-Mahrooqi", "Al-Shukaili", "Al-Mamari",
        "Khan", "Ahmed", "Ali", "Hassan", "Hussain", "Malik", "Rashid", "Karim",
    ],
}

# Oman mobile phone format: +968 + 9XXXXXXX (8 digits total)
# Domestic: 9XXXXXXX (8 digits starting with 9)
# International: +9689XXXXXXX (8 digits after +968, NO leading 0 after +968)
# Mobile prefix: 9 (after +968)
# Common mistake: +96809... (extra 0) - should be +9689...


def _generate_om_phone(rng: random.Random) -> str:
    """Generate Oman phone number: +9689 + 7 digits (mobile format)"""
    # Format: +9689 + 7 digits = 8 digits total after +968
    # Mobile starts with 9, followed by 7 more digits
    # Total length: 8 digits after +968
    mobile_digit = "9"
    # Generate 7 digits (total 8 digits after 9)
    rest = "".join(str(rng.randint(0, 9)) for _ in range(7))
    return f"+968{mobile_digit}{rest}"


def _generate_om_name(rng: random.Random, gender: str) -> str:
    """Generate Omani name - very flexible: 2-4 words, supports Latin and Arabic script, may have Al- prefix"""
    first = rng.choice(OM_NAMES["male"] if gender == "male" else OM_NAMES["female"])
    
    # 20% chance of first + last name (2 words)
    if rng.random() < 0.2:
        last = rng.choice(OM_NAMES["last"])
        return f"{first} {last}"
    
    # 40% chance of first + father's name + last (3 words)
    if rng.random() < 0.6:
        father = rng.choice(OM_NAMES["male"])
        last = rng.choice(OM_NAMES["last"])
        return f"{first} {father} {last}"
    
    # 40% chance of first + father's name + grandfather's name + last (4 words)
    father = rng.choice(OM_NAMES["male"])
    grandfather = rng.choice(OM_NAMES["male"])
    last = rng.choice(OM_NAMES["last"])
    return f"{first} {father} {grandfather} {last}"


def _generate_om_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _validate_om_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for OM profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Oman standards:
    - Full Name: Latin + Arabic script, 2-100 characters (2-4 words allowed, may have Al- prefix)
    - Governorate: Must be in OM_ADMIN (Oman uses "Governorate" / "Muhafazah" not "State")
    - City: Must belong to governorate (Wilayat)
    - Postal Code: OPTIONAL (Oman has NO personal postal code)
      Accept: "", "000", "PO Box", "PO Box XXXX", or 3-digit area code
    - Phone: +9689XXXXXXX (8 digits after +968, mobile starts with 9, NO leading 0 after +968)
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18
    - Street: Soft validation, allows landmark-based address, no house number common
    - National ID: Optional field, 7-9 digits (no hard validation, various formats)
    
    NOTE: Oman is "Middle East light" market:
    - Phone: Common mistake is +96809... (extra 0) - should be +9689...
    - Address: Landmark-based, house numbers not common, don't hard-validate content
    - Name: Supports both Latin and Arabic script (Arabic Unicode range)
    - Postal Code: Does NOT exist for personal use - must be optional (PO Box or 3-digit area code)
    - National ID: Not standardized, treat as optional free-text
    """
    import re
    from datetime import datetime, date
    
    # Rule 1: Full Name - Latin + Arabic script, 2-100 characters
    # IMPORTANT: Very flexible - 2-4 words allowed, supports Arabic script, may have Al- prefix
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 100:
        return False
    
    # Regex: Latin letters + Arabic script (Unicode \u0600-\u06FF) + spaces and hyphens
    # This includes Arabic letters, numbers, and common Arabic punctuation
    # May contain "Al-" prefix in names
    if not re.match(r'^[A-Za-z\u0600-\u06FF\s-]{2,100}$', full_name):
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
    
    # Check first name against gender (must have at least 2 words)
    if len(name_parts) < 2:
        return False
    
    first = name_parts[0]
    # Skip "Mohammed" prefix (very common in Oman)
    if first == "Mohammed" and len(name_parts) > 1:
        first = name_parts[1]
    
    # Only validate if name is in Latin script (not Arabic)
    if re.match(r'^[A-Za-z]+$', first):
        if gender in {"male", "other"}:
            if first not in OM_NAMES["male"]:
                return False
        elif gender == "female":
            if first not in OM_NAMES["female"]:
                return False
    
    # Rule 3: Governorate exists - Oman uses "Governorate" / "Muhafazah" not "State"
    governorate = str(profile.get("state_or_region", "")).strip()
    if governorate not in OM_ADMIN:
        return False
    
    # Rule 4: City exists in governorate
    city = str(profile.get("city", "")).strip()
    if city not in OM_ADMIN[governorate]["cities"]:
        return False
    
    # Rule 5: Postal Code - OPTIONAL (Oman has NO personal postal code)
    # Accept: "", "000", "PO Box", "PO Box XXXX", or 3-digit area code
    postal_code = str(profile.get("postal_code", "")).strip()
    if postal_code:
        # If provided, accept common placeholder values
        postal_upper = postal_code.upper()
        if postal_upper in ("000", "N/A", "NA"):
            pass  # Valid placeholder
        elif postal_upper.startswith("PO BOX") or postal_upper.startswith("P.O. BOX"):
            pass  # Valid PO Box format
        elif len(postal_code) == 3 and postal_code.isdigit():
            pass  # Accept 3-digit area code
        else:
            # Reject invalid formats
            return False
    
    # Rule 6: Street - Soft validation (allows landmark-based address)
    # Oman addresses are landmark-based, house numbers not common
    # Format examples:
    # - "Building 123, Al Khuwair" (with building number)
    # - "Near Sultan Qaboos Mosque, Bawshar" (landmark-based, no house number)
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 3:
        return False
    
    # Basic format check: must contain some letters and be reasonable length
    # Allow Latin, Arabic script, numbers, spaces, commas, etc.
    if not re.match(r'^[A-Za-z\u0600-\u06FF0-9\s/.,-]{3,200}$', street_address):
        return False
    
    # Rule 7: Phone - Must be +9689XXXXXXX (8 digits after +968)
    # CRITICAL: NO leading 0 after +968 (common mistake: +96809... should be +9689...)
    phone = str(profile.get("phone", "")).strip()
    
    # Normalize: Remove 00968 prefix if present (convert to +968)
    if phone.startswith("00968"):
        phone = "+968" + phone[5:]
    
    if not phone.startswith("+968"):
        return False
    
    # Extract digits after +968
    phone_digits = phone[4:].replace(" ", "").replace("-", "")
    
    # Must be 8 digits total after +968
    if len(phone_digits) != 8 or not phone_digits.isdigit():
        return False
    
    # First digit after +968 must be 9 (mobile prefix)
    # CRITICAL: Must NOT start with 0 (common mistake: +96809...)
    if phone_digits[0] != "9":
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
    # Oman has no standardized ID system (Resident Card / Omani ID, 7-9 digits)
    # If provided, treat as free-text, no regex validation
    national_id = profile.get("national_id", "").strip() if profile.get("national_id") else ""
    if national_id:
        # Basic check: should be 7-9 digits (but not hard-block)
        if not (len(national_id) >= 7 and len(national_id) <= 9 and national_id.isdigit()):
            # Soft validation: accept if reasonable format
            if len(national_id) < 5 or len(national_id) > 15:
                return False
    
    return True


def generate_om_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    governorate = rng.choice(list(OM_ADMIN.keys()))
    governorate_data = OM_ADMIN[governorate]

    city = rng.choice(list(governorate_data["cities"].keys()))
    city_data = governorate_data["cities"][city]

    area = rng.choice(list(city_data.keys()))

    gender = rng.choice(["male", "female"])
    full_name = _generate_om_name(rng, gender)

    phone = _generate_om_phone(rng)
    birthday = _generate_om_dob(rng, 25, 65)
    
    # Postal code: Oman has NO personal postal code
    # 60% chance of empty, 20% chance of "000", 10% chance of "PO Box", 10% chance of 3-digit area code
    postal_choice = rng.random()
    if postal_choice < 0.6:
        postal_code = ""
    elif postal_choice < 0.8:
        postal_code = "000"
    elif postal_choice < 0.9:
        po_box = rng.randint(100, 9999)
        postal_code = f"PO Box {po_box}"
    else:
        postal_code = f"{rng.randint(100, 999):03d}"

    # Generate street address (may include building number or landmark)
    landmarks = ["Sultan Qaboos Mosque", "City Center", "Main Market", "Hospital", "School"]
    landmark = rng.choice(landmarks)
    
    if rng.random() < 0.5:
        # 50% chance of building number format
        building = rng.randint(1, 999)
        street_address = f"Building {building}, {area}"
    else:
        # 50% chance of landmark-based address
        street_address = f"Near {landmark}, {area}"

    profile = {
        "country_iso_code": "OM",
        "country_name": get_country_name("OM"),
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
        # Generate a placeholder ID (7-9 digits)
        national_id = "".join(str(rng.randint(0, 9)) for _ in range(rng.randint(7, 9)))
        profile["national_id"] = national_id

    if not _validate_om_profile(profile):
        raise RuntimeError("OM profile generation failed validation unexpectedly.")

    return profile


# Export postal code ranges for compatibility (empty - Oman has no postal codes)
OM_POSTCODE_RANGES = {}

