"""
Saudi Arabia (SA) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing regions/cities/streets)
- City/Street -> exact postal code (no +/- variation)
- Exact street match (no substring)
- Deterministic via seed (same seed => same output)
"""
import random
from typing import Dict, Any, Optional
from datetime import date

from .base import get_country_name


# Saudi Arabia administrative hierarchy (Region -> City -> Streets with specific postal codes)
# Saudi Arabia postal codes: 5 digits
SA_ADMIN: Dict[str, Dict[str, Any]] = {
    "Riyadh": {
        "postcode_ranges": [(10000, 12999)],
        "cities": {
            "Riyadh": {
                "King Fahd Road": 11564,
                "Olaya Street": 12211,
                "Tahlia Street": 12211,
                "King Abdulaziz Road": 11177,
            },
        },
    },
    "Makkah": {
        "postcode_ranges": [(20000, 24999)],
        "cities": {
            "Jeddah": {
                "King Fahd Road": 21432,
                "Tahlia Street": 21432,
                "Corniche Road": 21421,
            },
            "Makkah": {
                "Ibrahim Al Khalil Street": 24231,
            },
        },
    },
    "Eastern Province": {
        "postcode_ranges": [(30000, 34999)],
        "cities": {
            "Dammam": {
                "King Faisal Road": 32245,
                "Corniche Road": 32245,
            },
            "Khobar": {
                "King Fahd Road": 34428,
            },
        },
    },
    "Al Madinah": {
        "postcode_ranges": [(40000, 42999)],
        "cities": {
            "Medina": {
                "King Fahd Road": 42311,
            },
        },
    },
}

# Saudi names dataset
SA_NAMES = {
    "male": [
        "محمد", "أحمد", "علي", "خالد", "عبدالله", "فهد", "سعود", "عمر",
        "يوسف", "عبدالرحمن", "مشعل", "نواف", "تركي", "فيصل", "بندر",
        "سلطان", "ماجد", "نايف", "عبدالعزيز", "حمد",
    ],
    "female": [
        "فاطمة", "عائشة", "خديجة", "مريم", "سارة", "نورا", "لينا", "ريم",
        "نورة", "هند", "لولوة", "سلمى", "دانة", "رغد", "جنى",
        "ليان", "تالا", "ياسمين", "شهد", "ريناد",
    ],
    "last": [
        "آل سعود", "العتيبي", "الدوسري", "الشمري", "الغامدي", "الحربي",
        "الزهراني", "القحطاني", "العنزي", "الخالدي", "المطيري", "الرشيد",
        "الجبير", "الفهيد", "الخليفة", "السالم", "الراشد", "المالك",
        "النجار", "العبيد",
    ],
}

# Saudi Arabia mobile phone prefixes (after +966): typically 9 digits starting with 5
SA_MOBILE_PREFIX = "5"


def _generate_sa_phone(rng: random.Random) -> str:
    """Generate Saudi Arabia phone number: +966 + 9 digits (mobile starts with 5)"""
    mobile_digit = SA_MOBILE_PREFIX
    rest = "".join(str(rng.randint(0, 9)) for _ in range(8))
    return f"+966{mobile_digit}{rest}"


def _generate_sa_name(rng: random.Random, gender: str) -> str:
    first = rng.choice(SA_NAMES["male"] if gender == "male" else SA_NAMES["female"])
    last = rng.choice(SA_NAMES["last"])
    return f"{first} {last}"


def _generate_sa_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _validate_sa_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for SA profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Saudi Arabia standards:
    - Full Name: Arabic script (Unicode \u0600-\u06FF), 2-50 chars, may contain "Al-" (ال)
    - Region: Must be in SA_ADMIN (Saudi Arabia uses "Region" not "State")
    - City: Must belong to region, may be Arabic or English
    - Postal Code: 5 digits, prefix should match region postal_ranges
    - Phone: +966 + 5xxxxxxxx (mobile starts with 5) = 9 digits total
    - Birthday: ISO format (YYYY-MM-DD, Gregorian), valid date, age 18-100
    - Street: Bilingual (Arabic/English), street name + house number
    """
    import re
    from datetime import datetime, date
    
    # Rule 1: Full Name - Arabic script, 2-50 characters
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 50:
        return False
    
    # Regex: Arabic Unicode range (\u0600-\u06FF) + spaces
    # This includes Arabic letters, numbers, and common Arabic punctuation
    # May contain "Al-" (ال) prefix in names
    if not re.match(r'^[\u0600-\u06FF\s]{2,50}$', full_name):
        return False
    
    # Rule 2: Name must match gender
    gender = str(profile.get("gender", "")).lower().strip()
    if gender not in {"male", "female"}:
        return False
    
    name_parts = full_name.split()
    if len(name_parts) < 2:
        return False
    
    first = name_parts[0]
    if gender == "male" and first not in SA_NAMES["male"]:
        return False
    if gender == "female" and first not in SA_NAMES["female"]:
        return False
    
    # Rule 3: Region exists - Saudi Arabia uses "Region" not "State"
    region = str(profile.get("state_or_region", "")).strip()
    if region not in SA_ADMIN:
        return False
    
    # Rule 4: City exists in region
    city = str(profile.get("city", "")).strip()
    if city not in SA_ADMIN[region]["cities"]:
        return False
    
    # Rule 5: Postal Code - Must be 5 digits
    postcode = str(profile.get("postal_code", "")).strip()
    if len(postcode) != 5 or not postcode.isdigit():
        return False
    postcode_int = int(postcode)
    
    # Validate postal code prefix matches region postal_ranges
    region_data = SA_ADMIN[region]
    postal_matches = False
    for lo, hi in region_data["postcode_ranges"]:
        if lo <= postcode_int <= hi:
            postal_matches = True
            break
    
    if not postal_matches:
        return False
    
    # Rule 6: Street Address - Bilingual (Arabic/English), street name + house number
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address:
        return False
    
    parts = street_address.split()
    if len(parts) < 2:
        return False
    
    # Extract street name: remove leading number (e.g., "5721 Olaya Street" -> "Olaya Street")
    # Or handle Arabic format (RTL)
    if parts[0].isdigit():
        street_name = " ".join(parts[1:])  # Skip number, take rest
    else:
        # Check if last part is a number (Arabic RTL format)
        if parts[-1].isdigit():
            street_name = " ".join(parts[:-1])  # Skip last number
        else:
            street_name = " ".join(parts)  # No number prefix, use all
    
    # Street must belong to city (exact match)
    city_data = SA_ADMIN[region]["cities"][city]
    if street_name not in city_data:
        return False
    
    # Rule 7: Postal code must match street
    expected_postcode = city_data[street_name]
    if postcode_int != expected_postcode:
        return False
    
    # Rule 8: Phone - Must be +966 + 9 digits (mobile starts with 5)
    phone = str(profile.get("phone", "")).strip()
    if not phone.startswith("+966"):
        return False
    
    # Extract digits after +966
    phone_digits = phone[4:].replace(" ", "").replace("-", "")
    if len(phone_digits) != 9 or not phone_digits.isdigit():
        return False
    
    # Mobile must start with 5
    if phone_digits[0] != SA_MOBILE_PREFIX:
        return False
    
    # Rule 9: Birthday - ISO format (YYYY-MM-DD, Gregorian), valid date, age 18-100
    birthday = str(profile.get("birthday", ""))
    try:
        # Check format: YYYY-MM-DD
        if not re.match(r'^\d{4}-\d{2}-\d{2}$', birthday):
            return False
        
        birth_date = datetime.strptime(birthday, "%Y-%m-%d").date()
        today = date.today()
        age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
        
        # Age must be between 18 and 100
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
    
    return True


def generate_sa_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    region = rng.choice(list(SA_ADMIN.keys()))
    region_data = SA_ADMIN[region]

    city = rng.choice(list(region_data["cities"].keys()))
    city_data = region_data["cities"][city]

    street_name = rng.choice(list(city_data.keys()))
    postcode = f"{city_data[street_name]:05d}"

    gender = rng.choice(["male", "female"])
    full_name = _generate_sa_name(rng, gender)

    phone = _generate_sa_phone(rng)
    birthday = _generate_sa_dob(rng, 25, 65)

    street_number = rng.randint(1, 9999)
    street_address = f"{street_number} {street_name}"

    profile = {
        "country_iso_code": "SA",
        "country_name": get_country_name("SA"),
        "full_name": full_name,
        "city": city,
        "state_or_region": region,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postcode,
    }

    if not _validate_sa_profile(profile):
        raise RuntimeError("SA profile generation failed validation unexpectedly.")

    return profile


# Export postal code ranges for compatibility
SA_POSTCODE_RANGES = {
    region: data["postcode_ranges"]
    for region, data in SA_ADMIN.items()
}

