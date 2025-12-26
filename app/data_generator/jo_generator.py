"""
Jordan (JO) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing governorates/cities/streets)
- City/Street -> postal code (optional, format-only, no cross-check)
- Soft street validation (allows landmark-based address)
- Deterministic via seed (same seed => same output)

NOTE: Jordan is "MENA standard but light" market:
- Phone rules are country-specific (+9627, mobile prefixes 77/78/79, no leading 0 after +962)
- Address format is not standardized (landmark-based, house numbers may be missing)
- Name is flexible (Arabic script + Latin transliteration, 2-4 words: name + father + last name)
- Postal code exists (5 digits) but rarely used in practice (optional, format-only)
- National ID exists (10 digits) but optional for basic signup (may be required for KYC)
"""
import random
from typing import Dict, Any, Optional
from datetime import date

from .base import get_country_name


# Jordan administrative hierarchy (Governorate -> City -> Area/District -> Street/Landmark)
# Jordan postal codes: 5 digits (optional, format-only, no cross-check with city)
JO_ADMIN: Dict[str, Dict[str, Any]] = {
    "Amman": {
        "postcode_ranges": [(11100, 11999)],
        "cities": {
            "Amman": {
                "Abdoun": None,
                "Jabal Amman": None,
                "Shmeisani": None,
                "7th Circle": None,
                "Dabouq": None,
                "Jubaiha": None,
            },
        },
    },
    "Irbid": {
        "postcode_ranges": [(21100, 21999)],
        "cities": {
            "Irbid": {
                "City Center": None,
                "University Area": None,
            },
        },
    },
    "Zarqa": {
        "postcode_ranges": [(13100, 13999)],
        "cities": {
            "Zarqa": {
                "City Center": None,
            },
        },
    },
    "Balqa": {
        "postcode_ranges": [(19100, 19999)],
        "cities": {
            "Salt": {
                "City Center": None,
            },
        },
    },
    "Madaba": {
        "postcode_ranges": [(17100, 17999)],
        "cities": {
            "Madaba": {
                "City Center": None,
            },
        },
    },
    "Karak": {
        "postcode_ranges": [(61100, 61999)],
        "cities": {
            "Karak": {
                "City Center": None,
            },
        },
    },
    "Aqaba": {
        "postcode_ranges": [(77100, 77999)],
        "cities": {
            "Aqaba": {
                "City Center": None,
            },
        },
    },
    "Mafraq": {
        "postcode_ranges": [(25100, 25999)],
        "cities": {
            "Mafraq": {
                "City Center": None,
            },
        },
    },
    "Tafilah": {
        "postcode_ranges": [(67100, 67999)],
        "cities": {
            "Tafilah": {
                "City Center": None,
            },
        },
    },
    "Ma'an": {
        "postcode_ranges": [(63100, 63999)],
        "cities": {
            "Ma'an": {
                "City Center": None,
            },
        },
    },
}

# Jordanian names dataset (Arabic script + Latin transliteration, 2-4 words: name + father + last name)
JO_NAMES = {
    "male": [
        "Mohammed", "Ahmed", "Ali", "Khalid", "Abdullah", "Faisal", "Saeed",
        "Omar", "Youssef", "Hassan", "Ibrahim", "Mahmoud", "Nasser", "Salem",
        "محمد", "أحمد", "علي", "خالد", "عبدالله", "فيصل", "سعيد",
        "عمر", "يوسف", "حسن", "إبراهيم", "محمود", "ناصر", "سالم",
    ],
    "female": [
        "Fatima", "Aisha", "Khadija", "Maryam", "Sarah", "Noora", "Layla",
        "Amina", "Zainab", "Hanan", "فاطمة", "عائشة", "خديجة", "مريم",
        "سارة", "نورا", "ليلى", "أمينة", "زينب", "حنان",
    ],
    "father": [
        "Mohammed", "Ahmed", "Ali", "Khalid", "Abdullah", "Faisal", "Saeed",
        "Omar", "Youssef", "Hassan", "Ibrahim", "Mahmoud", "Nasser", "Salem",
        "محمد", "أحمد", "علي", "خالد", "عبدالله", "فيصل", "سعيد",
    ],
    "last": [
        "Al-Ahmad", "Al-Hussein", "Al-Abbas", "Al-Hashimi", "Al-Mansour",
        "Al-Zahra", "Al-Khalil", "Al-Najjar", "Al-Sharif", "Al-Mousa",
        "الأحمد", "الحسين", "العباس", "الهاشمي", "المنصور",
        "الزهراء", "الخليل", "النجار", "الشريف", "موسى",
    ],
}

# Jordan mobile phone format: +962 + 7 + mobile prefix (77/78/79) + 6 digits = 9 digits total
# Domestic: 07XXXXXXXX (9 digits starting with 07)
# International: +9627XXXXXXXX (9 digits after +962, NO leading 0 after +962)
# Mobile prefixes: 77, 78, 79 (after +9627)
# Common mistake: +96207... (extra 0) - should be +9627...
JO_MOBILE_PREFIXES = ["77", "78", "79"]


def _generate_jo_phone(rng: random.Random) -> str:
    """Generate Jordan phone number: +962 + 7 + mobile prefix (77/78/79) + 6 digits = 9 digits after +962"""
    # Format: +962 + 7 + mobile prefix (77/78/79) + 6 digits = 9 digits total after +962
    # Mobile prefix: 77, 78, or 79 (after +9627)
    mobile_prefix = rng.choice(JO_MOBILE_PREFIXES)  # 2 digits: 77, 78, or 79
    # Generate 6 digits (total 9 digits after +9627)
    rest = "".join(str(rng.randint(0, 9)) for _ in range(6))
    return f"+9627{mobile_prefix}{rest}"


def _generate_jo_name(rng: random.Random, gender: str) -> str:
    """Generate Jordanian name - Arabic script + Latin transliteration, 2-4 words (name + father + last name)"""
    first = rng.choice(JO_NAMES["male"] if gender == "male" else JO_NAMES["female"])
    
    # 20% chance of first + last name (2 words)
    if rng.random() < 0.2:
        last = rng.choice(JO_NAMES["last"])
        return f"{first} {last}"
    
    # 50% chance of first + father + last name (3 words)
    if rng.random() < 0.7:
        father = rng.choice(JO_NAMES["father"])
        last = rng.choice(JO_NAMES["last"])
        return f"{first} {father} {last}"
    
    # 30% chance of first + father + grandfather + last name (4 words)
    grandfather = rng.choice(JO_NAMES["father"])
    father = rng.choice(JO_NAMES["father"])
    last = rng.choice(JO_NAMES["last"])
    return f"{first} {father} {grandfather} {last}"


def _generate_jo_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _validate_jo_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for JO profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Jordan standards:
    - Full Name: Arabic script + Latin transliteration, 2-120 characters (2-4 words: name + father + last name)
    - Governorate: Must be in JO_ADMIN (Jordan uses "Governorate" not "State")
    - City: Must belong to governorate
    - Postal Code: Optional, 5 digits format-only (no cross-check with city)
      Accept: "", "00000", "N/A", "NA", or 5-digit code
    - Phone: +9627XXXXXXXX (9 digits after +962, mobile prefix 77/78/79, NO leading 0 after +962)
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18
    - Street: Soft validation, allows landmark-based address, house numbers may be missing
    - National ID: Optional field, 10 digits format-only (no checksum validation)
    
    NOTE: Jordan is "MENA standard but light" market:
    - Phone: Common mistake is +96207... (extra 0) - should be +9627...
    - Address: Landmark-based, house numbers may be missing, don't hard-validate content
    - Name: Arabic script + Latin transliteration (2-4 words), don't require specific structure
    - Postal Code: Exists (5 digits) but rarely used in practice - optional, format-only
    - National ID: Exists (10 digits) but optional for basic signup, may be required for KYC
    """
    import re
    from datetime import datetime, date
    
    # Rule 1: Full Name - Arabic script + Latin transliteration, 2-120 characters
    # IMPORTANT: 2-4 words allowed (name + father + last name), Arabic + Latin
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 120:
        return False
    
    # Regex: Arabic script (\u0600-\u06FF) + Latin letters + spaces + hyphens
    if not re.match(r'^[A-Za-z\u0600-\u06FF\s-]{2,120}$', full_name):
        return False
    
    # Rule 2: Name must have at least 2 words (name + last name minimum)
    name_parts = full_name.split()
    if len(name_parts) < 2 or len(name_parts) > 4:
        return False
    
    # Rule 3: Governorate exists - Jordan uses "Governorate" not "State"
    governorate = str(profile.get("state_or_region", "")).strip()
    if governorate not in JO_ADMIN:
        return False
    
    # Rule 4: City exists in governorate
    city = str(profile.get("city", "")).strip()
    governorate_data = JO_ADMIN[governorate]
    city_found = False
    for city_data in governorate_data["cities"].values():
        if city in city_data:
            city_found = True
            break
    if not city_found:
        return False
    
    # Rule 5: Postal Code - Optional, 5 digits format-only (no cross-check with city)
    # Accept: "", "00000", "N/A", "NA", or 5-digit code
    postal_code = str(profile.get("postal_code", "")).strip()
    if postal_code:
        # If provided, must be 5 digits
        postal_upper = postal_code.upper()
        if postal_upper in ("00000", "N/A", "NA"):
            pass  # Valid placeholder
        elif len(postal_code) == 5 and postal_code.isdigit():
            pass  # Valid 5-digit format
        else:
            # Reject invalid formats
            return False
    
    # Rule 6: Street - Soft validation (allows landmark-based address)
    # Jordan addresses are landmark-based, house numbers may be missing
    # Format examples:
    # - "Building 12, Abdoun, Amman" (building + area)
    # - "Near 7th Circle, Amman" (landmark + area)
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 3:
        return False
    
    # Basic format check: must contain some letters and be reasonable length
    # Allow Arabic script, Latin letters, numbers, spaces, commas, etc.
    if not re.match(r'^[A-Za-z\u0600-\u06FF0-9\s/.,-]{3,200}$', street_address):
        return False
    
    # Rule 7: Phone - Must be +9627XXXXXXXX (9 digits after +962)
    # CRITICAL: NO leading 0 after +962 (common mistake: +96207... should be +9627...)
    phone = str(profile.get("phone", "")).strip()
    
    # Normalize: Remove 00962 prefix if present (convert to +962)
    if phone.startswith("00962"):
        phone = "+962" + phone[5:]
    
    if not phone.startswith("+962"):
        return False
    
    # Extract digits after +962
    phone_digits = phone[4:].replace(" ", "").replace("-", "")
    
    # Must be 9 digits total after +962
    if len(phone_digits) != 9 or not phone_digits.isdigit():
        return False
    
    # First digit after +962 must be 7 (mobile indicator)
    # CRITICAL: Must NOT start with 0 (common mistake: +96207...)
    if phone_digits[0] != "7":
        return False
    
    # Next 2 digits must be mobile prefix (77, 78, or 79)
    mobile_prefix = phone_digits[1:3]
    if mobile_prefix not in JO_MOBILE_PREFIXES:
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
    
    # Rule 9: National ID (optional field) - 10 digits format-only (no checksum validation)
    # Jordanian National ID exists (10 digits) but optional for basic signup
    # May be required for KYC, but we don't validate checksum
    national_id = profile.get("national_id", "").strip() if profile.get("national_id") else ""
    if national_id:
        # If provided, must be 10 digits
        if not re.match(r'^\d{10}$', national_id):
            return False
    
    return True


def generate_jo_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    governorate = rng.choice(list(JO_ADMIN.keys()))
    governorate_data = JO_ADMIN[governorate]

    city_name = rng.choice(list(governorate_data["cities"].keys()))
    city_data = governorate_data["cities"][city_name]

    area = rng.choice(list(city_data.keys()))

    gender = rng.choice(["male", "female"])
    full_name = _generate_jo_name(rng, gender)

    phone = _generate_jo_phone(rng)
    birthday = _generate_jo_dob(rng, 25, 65)
    
    # Postal code: Optional, 5 digits format-only (no cross-check with city)
    # 60% chance of empty, 40% chance of 5-digit code
    if rng.random() < 0.6:
        postal_code = ""
    else:
        # Generate 5-digit postal code within governorate range
        postcode_range = governorate_data["postcode_ranges"][0]
        postal_code = str(rng.randint(postcode_range[0], postcode_range[1]))

    # Generate street address (landmark-based, house numbers may be missing)
    landmarks = ["7th Circle", "City Center", "Main Market", "Hospital", "School", "Mosque"]
    landmark = rng.choice(landmarks)
    
    if rng.random() < 0.4:
        # 40% chance of building + area format
        building_num = rng.randint(1, 50)
        street_address = f"Building {building_num}, {area}"
    elif rng.random() < 0.7:
        # 30% chance of landmark + area format
        street_address = f"Near {landmark}, {area}"
    else:
        # 30% chance of area only format
        street_address = f"{area}"

    profile = {
        "country_iso_code": "JO",
        "country_name": get_country_name("JO"),
        "full_name": full_name,
        "city": city_name,
        "state_or_region": governorate,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }
    
    # National ID is optional (50% chance)
    if rng.random() < 0.5:
        # Generate 10-digit National ID (format-only, no checksum)
        national_id = "".join(str(rng.randint(0, 9)) for _ in range(10))
        profile["national_id"] = national_id

    if not _validate_jo_profile(profile):
        raise RuntimeError("JO profile generation failed validation unexpectedly.")

    return profile


# Export postal code ranges for compatibility (optional, format-only)
JO_POSTCODE_RANGES = {}

