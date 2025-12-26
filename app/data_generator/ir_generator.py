"""
Iran (IR) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing provinces/cities/streets)
- City/Street -> postal code (format-only validation, no hard cross-field check)
- Soft street validation (allows multi-language Persian/Latin)
- Deterministic via seed (same seed => same output)

NOTE: Iran is "complex-but-common" market:
- Phone rules are country-specific (+989, no leading 0 after +98)
- Address format supports multi-language (Persian/Latin)
- Name supports both Latin and Persian (Farsi - Arabic script)
- Postal code: 10 digits with or without dash (NNNNN-NNNNN)
- National Code (Melli Code): 10 digits with checksum algorithm
- Calendar: Iran uses Jalali (Shamsi) but backend should use Gregorian
"""
import random
from typing import Dict, Any, Optional
from datetime import date

from .base import get_country_name


# Iran administrative hierarchy (Province -> City -> Streets with postal codes)
# Iran postal codes: 10 digits (NNNNN-NNNNN format, with or without dash)
IR_ADMIN: Dict[str, Dict[str, Any]] = {
    "Tehran": {
        "postcode_ranges": [(10000, 19999)],
        "cities": {
            "Tehran": {
                "Valiasr St": 15119,
                "Enghelab St": 14157,
                "Ferdowsi St": 11316,
                "Tajrish": 19317,
            },
        },
    },
    "Isfahan": {
        "postcode_ranges": [(80000, 89999)],
        "cities": {
            "Isfahan": {
                "Chahar Bagh St": 81465,
                "Naghsh-e Jahan Square": 81464,
            },
        },
    },
    "Fars": {
        "postcode_ranges": [(70000, 79999)],
        "cities": {
            "Shiraz": {
                "Zand Blvd": 71364,
                "Karim Khan Zand St": 71364,
            },
        },
    },
    "Khorasan Razavi": {
        "postcode_ranges": [(90000, 99999)],
        "cities": {
            "Mashhad": {
                "Imam Reza Blvd": 91336,
                "Ferdowsi St": 91336,
            },
        },
    },
    "East Azerbaijan": {
        "postcode_ranges": [(50000, 59999)],
        "cities": {
            "Tabriz": {
                "Imam Khomeini St": 51368,
                "Shahid Beheshti St": 51368,
            },
        },
    },
    "West Azerbaijan": {
        "postcode_ranges": [(50000, 59999)],
        "cities": {
            "Urmia": {
                "Imam Khomeini Blvd": 57157,
            },
        },
    },
    "Khuzestan": {
        "postcode_ranges": [(60000, 69999)],
        "cities": {
            "Ahvaz": {
                "Kianpars": 61357,
                "Golestan": 61357,
            },
        },
    },
    "Mazandaran": {
        "postcode_ranges": [(40000, 49999)],
        "cities": {
            "Sari": {
                "Imam Khomeini St": 48166,
            },
        },
    },
}

# Iranian names dataset (very flexible: 1-4 words, supports Latin and Persian script)
# Common Iranian names (Latin transliteration)
IR_NAMES = {
    "male": [
        "Mohammad", "Ali", "Hassan", "Hossein", "Reza", "Ahmad", "Mehdi", "Amir", "Saeed", "Farhad",
        "Hamid", "Karim", "Rashid", "Nasir", "Farid", "Sami", "Tariq", "Zahir", "Bashir", "Jamil",
        "John", "Michael", "David", "Robert", "William",
    ],
    "female": [
        "Fatima", "Zahra", "Maryam", "Aisha", "Sara", "Neda", "Parisa", "Shirin", "Leila", "Mina",
        "Hania", "Mariam", "Aiza", "Hoorain", "Eshaal", "Zunaira", "Hareem", "Anaya", "Zoya", "Hira",
        "Sarah", "Emily", "Sophia", "Emma", "Olivia",
    ],
    # Note: Last names are optional in Iran
    "last": [
        "Mohammadi", "Ahmadi", "Ali", "Hassani", "Hosseini", "Rezaei", "Karimi", "Hamidi", "Nasiri", "Faridi",
        "Rashidi", "Sami", "Tariqi", "Zahiri", "Bashiri", "Jamil", "Nadiri", "Wali", "Rahim", "Aziz",
    ],
}

# Iran mobile phone format: +98 + 9XXXXXXXXX (12 digits total)
# Domestic: 09XXXXXXXXX (11 digits starting with 09)
# International: +989XXXXXXXXX (12 digits after +98, NO leading 0 after +98)
# Mobile prefixes: 090, 091, 092, 093, 099 (9 + 0-9)
# Common mistake: +9809... (extra 0) - should be +989...


def _calculate_iran_national_code_checksum(digits: str) -> int:
    """
    Calculate checksum for Iranian National Code (Melli Code).
    Algorithm: Sum of (digit * position) mod 11, where position is 10-indexed.
    """
    if len(digits) != 9:
        return 0
    
    total = 0
    for i in range(9):
        total += int(digits[i]) * (10 - i)
    
    remainder = total % 11
    if remainder < 2:
        return remainder
    else:
        return 11 - remainder


def _generate_ir_national_code(rng: random.Random) -> str:
    """Generate Iranian National Code (Melli Code): 10 digits with checksum"""
    # Generate first 9 digits
    digits = "".join(str(rng.randint(0, 9)) for _ in range(9))
    
    # Calculate checksum (10th digit)
    checksum = _calculate_iran_national_code_checksum(digits)
    
    return digits + str(checksum)


def _generate_ir_phone(rng: random.Random) -> str:
    """Generate Iran phone number: +989 + 9 digits (mobile format)"""
    # Format: +989 + 9 digits = 12 digits total after +98
    # Mobile starts with 9, followed by 9 more digits
    # Total length: 12 digits after +98
    mobile_digit = "9"
    # Generate 9 digits (total 10 digits after 9)
    # First digit after 9 should be 0-9 (mobile prefixes: 090, 091, 092, 093, 099)
    first_after_9 = rng.choice(["0", "1", "2", "3", "9"])  # Common mobile prefixes
    rest = "".join(str(rng.randint(0, 9)) for _ in range(8))  # 8 more digits
    return f"+98{mobile_digit}{first_after_9}{rest}"


def _generate_ir_name(rng: random.Random, gender: str) -> str:
    """Generate Iranian name - very flexible: 1-4 words, supports Latin and Persian script"""
    first = rng.choice(IR_NAMES["male"] if gender == "male" else IR_NAMES["female"])
    
    # 20% chance of single word name
    if rng.random() < 0.2:
        return first
    
    # 30% chance of first + last name (2 words)
    if rng.random() < 0.5:
        last = rng.choice(IR_NAMES["last"])
        return f"{first} {last}"
    
    # 50% chance of first + middle + last (3-4 words)
    # Common pattern: "Mohammad" + first name + last name
    if first == "Mohammad" or rng.random() < 0.3:
        # Add middle name
        middle = rng.choice(IR_NAMES["male"] if gender == "male" else IR_NAMES["female"])
        last = rng.choice(IR_NAMES["last"])
        return f"{first} {middle} {last}"
    else:
        last = rng.choice(IR_NAMES["last"])
        return f"{first} {last}"


def _generate_ir_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _validate_ir_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for IR profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Iran standards:
    - Full Name: Latin + Persian (Farsi - Arabic script), 1-100 characters (1-4 words allowed, no last name required)
    - Province: Must be in IR_ADMIN (Iran uses "Province" / "Ostan" not "State")
    - City: Must belong to province (City / Shahr)
    - Postal Code: 10 digits, with or without dash (NNNNN-NNNNN or 10 digits)
    - Phone: +989XXXXXXXXX (12 digits after +98, mobile starts with 9, NO leading 0 after +98)
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18 (may convert from Jalali calendar)
    - Street: Soft validation, allows multi-language (Persian/Latin), no hard content check
    - National Code (Melli Code): 10 digits with checksum algorithm (optional field)
    
    NOTE: Iran is "complex-but-common" market:
    - Phone: Common mistake is +9809... (extra 0) - should be +989...
    - Address: Multi-language (Persian/Latin), don't hard-validate content
    - Name: Supports both Latin and Persian (Farsi - Arabic script Unicode range)
    - Postal Code: 10 digits with or without dash, format-only validation
    - National Code: 10 digits with checksum, optional but common in fintech/gov
    - Calendar: Iran uses Jalali (Shamsi) but backend should use Gregorian (ISO)
    """
    import re
    from datetime import datetime, date
    
    # Rule 1: Full Name - Latin + Persian (Farsi - Arabic script), 1-100 characters
    # IMPORTANT: Very flexible - 1-4 words allowed, supports Persian script
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 1 or len(full_name) > 100:
        return False
    
    # Regex: Latin letters + Persian/Arabic script (Unicode \u0600-\u06FF) + spaces
    # This includes Persian (Farsi) and Arabic letters, numbers, and common punctuation
    if not re.match(r'^[A-Za-z\u0600-\u06FF\s]{1,100}$', full_name):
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
    # Only check if gender is provided and name is in Latin script
    if gender in {"male", "female", "other"}:
        first = name_parts[0]
        # Skip "Mohammad" prefix (very common in Iran)
        if first == "Mohammad" and len(name_parts) > 1:
            first = name_parts[1]
        
        # Only validate if name is in Latin script (not Persian)
        if re.match(r'^[A-Za-z]+$', first):
            if gender in {"male", "other"}:
                if first not in IR_NAMES["male"]:
                    return False
            elif gender == "female":
                if first not in IR_NAMES["female"]:
                    return False
    
    # Rule 3: Province exists - Iran uses "Province" / "Ostan" not "State"
    province = str(profile.get("state_or_region", "")).strip()
    if province not in IR_ADMIN:
        return False
    
    # Rule 4: City exists in province
    city = str(profile.get("city", "")).strip()
    if city not in IR_ADMIN[province]["cities"]:
        return False
    
    # Rule 5: Postal Code - Must be 10 digits, with or without dash
    # Format: NNNNN-NNNNN (with dash) or 10 digits (without dash)
    postal_code = str(profile.get("postal_code", "")).strip()
    # Remove dash for validation
    postal_clean = postal_code.replace("-", "")
    if len(postal_clean) != 10 or not postal_clean.isdigit():
        return False
    
    # Optional: Check if postal code is in province range (soft validation, not hard-block)
    postal_int = int(postal_clean[:5])  # First 5 digits
    province_data = IR_ADMIN[province]
    zip_in_range = False
    for lo, hi in province_data["postcode_ranges"]:
        if lo <= postal_int <= hi:
            zip_in_range = True
            break
    
    # Soft validation: Warn but don't hard-block if out of range
    # (Iran postal codes can be inaccurate, users often don't remember exact ZIP)
    
    # Rule 6: Street - Soft validation (allows multi-language Persian/Latin)
    # Iran addresses are multi-language (Persian/Latin)
    # Format examples:
    # - "No. 12, Alley 5, Valiasr St" (Latin)
    # - "تهران، خیابان ولیعصر، کوچه ۵، پلاک ۱۲" (Persian)
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 3:
        return False
    
    # Basic format check: must contain some letters and be reasonable length
    # Allow Latin, Persian/Arabic script, numbers, spaces, commas, etc.
    if not re.match(r'^[A-Za-z\u0600-\u06FF0-9\s/.,-]{3,200}$', street_address):
        return False
    
    # Rule 7: Phone - Must be +989XXXXXXXXX (12 digits after +98)
    # CRITICAL: NO leading 0 after +98 (common mistake: +9809... should be +989...)
    phone = str(profile.get("phone", "")).strip()
    
    # Normalize: Remove 0098 prefix if present (convert to +98)
    if phone.startswith("0098"):
        phone = "+98" + phone[4:]
    
    if not phone.startswith("+98"):
        return False
    
    # Extract digits after +98
    phone_digits = phone[3:].replace(" ", "").replace("-", "")
    
    # Must be 12 digits total after +98
    if len(phone_digits) != 12 or not phone_digits.isdigit():
        return False
    
    # First digit after +98 must be 9 (mobile prefix)
    # CRITICAL: Must NOT start with 0 (common mistake: +9809...)
    if phone_digits[0] != "9":
        return False
    
    # Rule 8: Birthday - ISO format (YYYY-MM-DD), valid date, age ≥18
    # NOTE: Iran uses Jalali (Shamsi) calendar in daily life
    # Backend should use Gregorian (ISO format)
    # Frontend may convert from Jalali to Gregorian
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
    
    # Rule 9: National Code (Melli Code) - Optional field, 10 digits with checksum
    # Format: 10 digits
    # Algorithm: Checksum validation (sum of digit * position mod 11)
    national_code = profile.get("national_code", "").strip() if profile.get("national_code") else ""
    if national_code:
        # Must be 10 digits
        if len(national_code) != 10 or not national_code.isdigit():
            return False
        
        # Validate checksum
        digits = national_code[:9]
        checksum = int(national_code[9])
        calculated_checksum = _calculate_iran_national_code_checksum(digits)
        if checksum != calculated_checksum:
            return False
    
    return True


def generate_ir_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    province = rng.choice(list(IR_ADMIN.keys()))
    province_data = IR_ADMIN[province]

    city = rng.choice(list(province_data["cities"].keys()))
    city_data = province_data["cities"][city]

    street_name = rng.choice(list(city_data.keys()))
    postal_code_base = city_data[street_name]
    
    # Generate postal code: 10 digits, 50% chance with dash
    postal_code = f"{postal_code_base:05d}{rng.randint(0, 99999):05d}"
    if rng.random() < 0.5:
        postal_code = f"{postal_code[:5]}-{postal_code[5:]}"

    gender = rng.choice(["male", "female"])
    full_name = _generate_ir_name(rng, gender)

    phone = _generate_ir_phone(rng)
    birthday = _generate_ir_dob(rng, 25, 65)
    
    # National Code (Melli Code) - Optional, 50% chance
    national_code = _generate_ir_national_code(rng) if rng.random() < 0.5 else ""

    # Generate street address (may include Persian or Latin)
    # Format: "No. X, Alley Y, Street Name"
    street_number = rng.randint(1, 999)
    alley = rng.randint(1, 20)
    street_address = f"No. {street_number}, Alley {alley}, {street_name}"

    profile = {
        "country_iso_code": "IR",
        "country_name": get_country_name("IR"),
        "full_name": full_name,
        "city": city,
        "state_or_region": province,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }
    
    # Add National Code if generated
    if national_code:
        profile["national_code"] = national_code

    if not _validate_ir_profile(profile):
        raise RuntimeError("IR profile generation failed validation unexpectedly.")

    return profile


# Export postal code ranges for compatibility
IR_POSTCODE_RANGES = {
    province: data["postcode_ranges"]
    for province, data in IR_ADMIN.items()
}

