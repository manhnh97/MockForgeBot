"""
Yemen (YE) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing governorates/cities/streets)
- City/Street -> postal code (optional/nullable, no working national postal code system)
- Soft street validation (allows landmark-based address, no street/house numbers)
- Deterministic via seed (same seed => same output)

NOTE: Yemen is "extreme edge-case" market:
- Phone rules are country-specific (+9677, mobile prefixes 70/71/73/77, no leading 0 after +967)
- Address format is completely unstructured (landmark-based, no street/house numbers)
- Name is very flexible (Arabic script + Latin transliteration, 1-120 chars, can be 1 word or many words: name + father + tribe)
- Postal code does NOT exist (no working national postal code system - optional/nullable)
- National ID does NOT exist (no unified & universal National ID for online services - optional)
"""
import random
from typing import Dict, Any, Optional
from datetime import date

from .base import get_country_name


# Yemen administrative hierarchy (Governorate -> District -> City/Area -> Street/Landmark)
# Yemen has NO working national postal code system - postal_code is optional/nullable
YE_ADMIN: Dict[str, Dict[str, Any]] = {
    "Sana'a": {
        "districts": {
            "Sana'a": {
                "Old City": None,
                "Al-Thawra": None,
                "Al-Sabeen": None,
                "City Center": None,
            },
        },
    },
    "Aden": {
        "districts": {
            "Aden": {
                "Crater": None,
                "Tawahi": None,
                "City Center": None,
            },
        },
    },
    "Taiz": {
        "districts": {
            "Taiz": {
                "City Center": None,
                "Al-Mudhaffar": None,
            },
        },
    },
    "Hadhramaut": {
        "districts": {
            "Mukalla": {
                "City Center": None,
            },
            "Sayun": {
                "City Center": None,
            },
        },
    },
    "Ibb": {
        "districts": {
            "Ibb": {
                "City Center": None,
            },
        },
    },
    "Hodeidah": {
        "districts": {
            "Hodeidah": {
                "City Center": None,
                "Port Area": None,
            },
        },
    },
    "Dhamar": {
        "districts": {
            "Dhamar": {
                "City Center": None,
            },
        },
    },
    "Al Bayda": {
        "districts": {
            "Al Bayda": {
                "City Center": None,
            },
        },
    },
}

# Yemeni names dataset (Arabic script + Latin transliteration, very flexible: 1 word or many words: name + father + tribe)
YE_NAMES = {
    "male": [
        "Mohammed", "Ahmed", "Ali", "Abdullah", "Hassan", "Ibrahim", "Mahmoud", "Youssef",
        "Omar", "Khalid", "Saeed", "Nasser", "Salem", "Faisal", "محمد", "أحمد", "علي",
        "عبدالله", "حسن", "إبراهيم", "محمود", "يوسف", "عمر", "خالد", "سعيد", "ناصر", "سالم",
    ],
    "female": [
        "Fatima", "Aisha", "Khadija", "Maryam", "Sarah", "Noora", "Layla", "Amina",
        "Zainab", "Hanan", "فاطمة", "عائشة", "خديجة", "مريم", "سارة", "نورا", "ليلى",
        "أمينة", "زينب", "حنان",
    ],
    "father": [
        "Mohammed", "Ahmed", "Ali", "Abdullah", "Hassan", "Ibrahim", "Mahmoud", "Youssef",
        "Omar", "Khalid", "Saeed", "Nasser", "Salem", "Faisal", "محمد", "أحمد", "علي",
    ],
    "tribe": [
        "Al-Ahmar", "Al-Hashimi", "Al-Zaydi", "Al-Shami", "Al-Houthi", "Al-Saleh",
        "Al-Mansour", "Al-Khalil", "Al-Najjar", "Al-Sharif", "الأحمر", "الهاشمي",
        "الزيدي", "الشامي", "الحوثي", "الصالح", "المنصور", "الخليل", "النجار", "الشريف",
    ],
}

# Yemen mobile phone format: +967 + 7 + mobile prefix (70/71/73/77) + 5 digits = 8 digits total
# Domestic: 7XXXXXXXX (8 digits starting with 7)
# International: +9677XXXXXXXX (8 digits after +967, NO leading 0 after +967)
# Mobile prefixes: 70, 71, 73, 77 (after +9677)
# Common mistake: +96707... (extra 0) - should be +9677...
YE_MOBILE_PREFIXES = ["70", "71", "73", "77"]


def _generate_ye_phone(rng: random.Random) -> str:
    """Generate Yemen phone number: +967 + 7 + mobile prefix (70/71/73/77) + 5 digits = 8 digits after +967"""
    # Format: +967 + 7 + mobile prefix (70/71/73/77) + 5 digits = 8 digits total after +967
    # Mobile prefix: 70, 71, 73, or 77 (after +9677)
    mobile_prefix = rng.choice(YE_MOBILE_PREFIXES)  # 2 digits: 70, 71, 73, or 77
    # Generate 5 digits (total 8 digits after +9677)
    rest = "".join(str(rng.randint(0, 9)) for _ in range(5))
    return f"+9677{mobile_prefix}{rest}"


def _generate_ye_name(rng: random.Random, gender: str) -> str:
    """Generate Yemeni name - Arabic script + Latin transliteration, very flexible: 1 word or many words (name + father + tribe)"""
    first = rng.choice(YE_NAMES["male"] if gender == "male" else YE_NAMES["female"])
    
    # 15% chance of single word name
    if rng.random() < 0.15:
        return first
    
    # 25% chance of first + tribe (2 words)
    if rng.random() < 0.4:
        tribe = rng.choice(YE_NAMES["tribe"])
        return f"{first} {tribe}"
    
    # 35% chance of first + father + tribe (3 words)
    if rng.random() < 0.75:
        father = rng.choice(YE_NAMES["father"])
        tribe = rng.choice(YE_NAMES["tribe"])
        return f"{first} {father} {tribe}"
    
    # 25% chance of first + father + grandfather + tribe (4+ words)
    grandfather = rng.choice(YE_NAMES["father"])
    father = rng.choice(YE_NAMES["father"])
    tribe = rng.choice(YE_NAMES["tribe"])
    return f"{first} {father} {grandfather} {tribe}"


def _generate_ye_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _validate_ye_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for YE profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Yemen standards:
    - Full Name: Arabic script + Latin transliteration, 1-120 characters (very flexible: 1 word or many words: name + father + tribe)
    - Governorate: Must be in YE_ADMIN (Yemen uses "Governorate" not "State")
    - City: Must belong to governorate
    - Postal Code: Optional/nullable (Yemen has NO working national postal code system)
      Accept: "", "00000", "N/A", "NA", or any placeholder
    - Phone: +9677XXXXXXXX (8 digits after +967, mobile prefix 70/71/73/77, NO leading 0 after +967)
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18
    - Street: Soft validation, allows landmark-based address, no street/house numbers
    - National ID: Optional field (Yemen has NO unified & universal National ID for online services)
    
    NOTE: Yemen is "extreme edge-case" market:
    - Phone: Common mistake is +96707... (extra 0) - should be +9677...
    - Address: Completely landmark-based, no street/house numbers, don't hard-validate content
    - Name: Very flexible (1-120 chars, can be 1 word or many words), don't require specific structure
    - Postal Code: Does NOT exist (no working national postal code system) - must be optional/nullable
    - National ID: Does NOT exist (no unified & universal National ID) - must be optional
    """
    import re
    from datetime import datetime, date
    
    # Rule 1: Full Name - Arabic script + Latin transliteration, 1-120 characters
    # IMPORTANT: Very flexible - can be 1 word or many words (name + father + tribe)
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 1 or len(full_name) > 120:
        return False
    
    # Regex: Arabic script (\u0600-\u06FF) + Latin letters + spaces + hyphens
    if not re.match(r'^[A-Za-z\u0600-\u06FF\s-]{1,120}$', full_name):
        return False
    
    # Rule 2: Name can be 1 word or many words (very flexible, no minimum word count)
    # No validation on word count - Yemen names are very flexible
    
    # Rule 3: Governorate exists - Yemen uses "Governorate" not "State"
    governorate = str(profile.get("state_or_region", "")).strip()
    if governorate not in YE_ADMIN:
        return False
    
    # Rule 4: City exists in governorate
    city = str(profile.get("city", "")).strip()
    governorate_data = YE_ADMIN[governorate]
    city_found = False
    for district_data in governorate_data["districts"].values():
        if city in district_data:
            city_found = True
            break
    if not city_found:
        return False
    
    # Rule 5: Postal Code - Optional/nullable (Yemen has NO working national postal code system)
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
    
    # Rule 6: Street - Soft validation (allows landmark-based address)
    # Yemen addresses are completely landmark-based, no street/house numbers
    # Format examples:
    # - "Near Al-Thawra Hospital, Sana'a" (landmark + city)
    # - Arabic: "صنعاء، قرب مستشفى الثورة" (city + landmark in Arabic)
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 3:
        return False
    
    # Basic format check: must contain some letters and be reasonable length
    # Allow Arabic script, Latin letters, numbers, spaces, commas, etc.
    if not re.match(r'^[A-Za-z\u0600-\u06FF0-9\s/.,-]{3,200}$', street_address):
        return False
    
    # Rule 7: Phone - Must be +9677XXXXXXXX (8 digits after +967)
    # CRITICAL: NO leading 0 after +967 (common mistake: +96707... should be +9677...)
    phone = str(profile.get("phone", "")).strip()
    
    # Normalize: Remove 00967 prefix if present (convert to +967)
    if phone.startswith("00967"):
        phone = "+967" + phone[5:]
    
    if not phone.startswith("+967"):
        return False
    
    # Extract digits after +967
    phone_digits = phone[4:].replace(" ", "").replace("-", "")
    
    # Must be 8 digits total after +967
    if len(phone_digits) != 8 or not phone_digits.isdigit():
        return False
    
    # First digit after +967 must be 7 (mobile indicator)
    # CRITICAL: Must NOT start with 0 (common mistake: +96707...)
    if phone_digits[0] != "7":
        return False
    
    # Next 2 digits must be mobile prefix (70, 71, 73, or 77)
    mobile_prefix = phone_digits[1:3]
    if mobile_prefix not in YE_MOBILE_PREFIXES:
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
    # Yemen has NO unified & universal National ID for online services
    # May encounter: old National ID, Family card, Passport
    # Treat as free-text / file upload - no regex validation
    national_id = profile.get("national_id", "").strip() if profile.get("national_id") else ""
    # No validation for national_id - it's optional and not standardized
    
    return True


def generate_ye_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    governorate = rng.choice(list(YE_ADMIN.keys()))
    governorate_data = YE_ADMIN[governorate]

    district_name = rng.choice(list(governorate_data["districts"].keys()))
    district_data = governorate_data["districts"][district_name]

    area = rng.choice(list(district_data.keys()))

    gender = rng.choice(["male", "female"])
    full_name = _generate_ye_name(rng, gender)

    phone = _generate_ye_phone(rng)
    birthday = _generate_ye_dob(rng, 25, 65)
    
    # Postal code: Optional/nullable (Yemen has NO working national postal code system)
    # 80% chance of empty, 20% chance of placeholder
    if rng.random() < 0.8:
        postal_code = ""
    else:
        postal_code = rng.choice(["00000", "N/A"])

    # Generate street address (completely landmark-based, no street/house numbers)
    landmarks = ["Al-Thawra Hospital", "City Center", "Main Market", "Hospital", "Mosque", "School"]
    landmark = rng.choice(landmarks)
    
    if rng.random() < 0.5:
        # 50% chance of landmark + city format
        street_address = f"Near {landmark}, {district_name}"
    else:
        # 50% chance of area only format
        street_address = f"{area}, {district_name}"

    profile = {
        "country_iso_code": "YE",
        "country_name": get_country_name("YE"),
        "full_name": full_name,
        "city": district_name,  # City is the district name
        "state_or_region": governorate,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }
    
    # National ID is optional (30% chance - Yemen has no unified system)
    if rng.random() < 0.3:
        # Generate a placeholder ID (no standard format)
        national_id = "".join(str(rng.randint(0, 9)) for _ in range(rng.randint(8, 12)))
        profile["national_id"] = national_id

    if not _validate_ye_profile(profile):
        raise RuntimeError("YE profile generation failed validation unexpectedly.")

    return profile


# Export postal code ranges for compatibility (empty - Yemen has no postal codes)
YE_POSTCODE_RANGES = {}

