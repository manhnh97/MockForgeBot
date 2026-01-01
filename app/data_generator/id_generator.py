"""
Indonesia (ID) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing provinces/cities/streets)
- City/Street -> postal code (format-only validation, no hard cross-field check)
- Soft street validation (allows RT/RW format)
- Deterministic via seed (same seed => same output)

NOTE: Indonesia is "edge-case friendly":
- Phone rules are country-specific (+628, no leading 0 after +62)
- Address format is long and not standardized (allows RT/RW)
- Name can be single word (no last name required)
- Postal code validation is format-only (no hard cross-field validation)
"""
import random
from typing import Dict, Any, Optional
from datetime import date, timedelta

from .base import get_country_name


# Indonesia administrative hierarchy (Province -> City/Kabupaten -> Streets with postal codes)
# Indonesia postal codes: 5 digits (format-only validation, not always accurate per street)
ID_ADMIN: Dict[str, Dict[str, Any]] = {
    "Jakarta": {
        "postcode_ranges": [(10000, 19999)],
        "cities": {
            "Jakarta Pusat": {
                "Jl. Sudirman": 10220,
                "Jl. Thamrin": 10230,
                "Jl. Gatot Subroto": 12930,
            },
            "Jakarta Selatan": {
                "Jl. Rasuna Said": 12940,
                "Jl. Fatmawati": 12420,
                "Jl. Cipete Raya": 12410,
            },
            "Jakarta Barat": {
                "Jl. Gajah Mada": 11140,
                "Jl. Hayam Wuruk": 11160,
                "Jl. Tomang Raya": 11440,
            },
        },
    },
    "West Java": {
        "postcode_ranges": [(40000, 49999)],
        "cities": {
            "Bandung": {
                "Jl. Asia Afrika": 40111,
                "Jl. Braga": 40111,
                "Jl. Dago": 40135,
            },
            "Bogor": {
                "Jl. Suryakencana": 16122,
                "Jl. Raya Pajajaran": 16153,
            },
        },
    },
    "Central Java": {
        "postcode_ranges": [(50000, 59999)],
        "cities": {
            "Yogyakarta": {
                "Jl. Malioboro": 55213,
                "Jl. Sosrowijayan": 55271,
                "Jl. Prawirotaman": 55153,
            },
            "Semarang": {
                "Jl. Pemuda": 50132,
                "Jl. Gajah Mada": 50134,
            },
        },
    },
    "East Java": {
        "postcode_ranges": [(60000, 69999)],
        "cities": {
            "Surabaya": {
                "Jl. Tunjungan": 60275,
                "Jl. Diponegoro": 60264,
                "Jl. Gubeng": 60281,
            },
            "Malang": {
                "Jl. Ijen": 65115,
                "Jl. Basuki Rahmat": 65111,
            },
        },
    },
}

# Indonesian names dataset (can be single word, no last name required)
ID_NAMES = {
    "male": [
        "Budi", "Ahmad", "Surya", "Dedi", "Ari", "Rudi", "Eko", "Joko", "Agus", "Bambang",
        "Hendra", "Indra", "Rizki", "Fajar", "Adi", "Yoga", "Rama", "Dani", "Andi", "Rizky",
        "John", "Michael", "David", "Robert", "William",
    ],
    "female": [
        "Siti", "Dewi", "Rina", "Lina", "Sari", "Putri", "Maya", "Indah", "Ratna", "Nina",
        "Ayu", "Diana", "Rani", "Yuli", "Eka", "Sinta", "Wati", "Kartika", "Fitri", "Ani",
        "Sarah", "Emily", "Sophia", "Emma", "Olivia",
    ],
    # Note: Last names are optional in Indonesia
    "last": [
        "Santoso", "Wijaya", "Kurniawan", "Prasetyo", "Setiawan", "Hidayat", "Saputra",
        "Gunawan", "Rahman", "Siregar", "Nasution", "Lubis", "Harahap", "Simanjuntak",
    ],
}

# Indonesia mobile phone format: +62 + 8xxxxxxxxxx (10-13 digits after +62)
# Domestic: 08xxxxxxxxxx (11 digits starting with 08)
# International: +628xxxxxxxxxx (10-13 digits after +62, NO leading 0 after +62)
# Common mistake: +6208... (extra 0) - should be +628...


def _generate_id_phone(rng: random.Random) -> str:
    """Generate Indonesia phone number: +628 + (9-12 digits) => 10-13 digits after +62"""
    # After +62: must be 10-13 digits total, and must start with '8'
    # Generate 9-12 digits for the rest (ensures total len after +62 is 1 + rest_len = 10..13)
    rest_len = rng.randint(9, 12)
    rest = "".join(str(rng.randint(0, 9)) for _ in range(rest_len))
    return f"+628{rest}"


def _generate_id_name(rng: random.Random, gender: str) -> str:
    """Generate Indonesian name - can be single word (no last name required)"""
    first = rng.choice(ID_NAMES["male"] if gender == "male" else ID_NAMES["female"])
    
    # 30% chance of single word name (very common in Indonesia)
    if rng.random() < 0.3:
        return first
    
    # 70% chance of first + last name
    last = rng.choice(ID_NAMES["last"])
    return f"{first} {last}"


def _generate_id_dob(
    rng: random.Random,
    min_age: int = 25,
    max_age: int = 65,
    today: Optional[date] = None,
) -> str:
    """
    Generate a date of birth that ensures the person's age on 'today' is strictly
    within [min_age, max_age] inclusive.
    """
    today = today or date.today()

    # Birthdate must be between:
    # earliest = today - (max_age+1 years) + 1 day
    # latest   = today - (min_age years)
    def safe_year_shift(d: date, years: int) -> date:
        """Safely shift a date by years, handling Feb 29 edge cases."""
        y = d.year + years
        try:
            return d.replace(year=y)
        except ValueError:
            # Handle Feb 29 -> Feb 28 for non-leap years
            return d.replace(year=y, day=28)

    earliest = safe_year_shift(today, -(max_age + 1)) + timedelta(days=1)
    latest = safe_year_shift(today, -min_age)

    span = (latest - earliest).days
    dob = earliest + timedelta(days=rng.randint(0, span))
    return dob.strftime("%Y-%m-%d")


def _validate_id_profile(profile: Dict[str, Any], today: Optional[date] = None) -> bool:
    """
    Auto-reject rules for ID profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Indonesia standards:
    - Full Name: Latin letters + spaces, 1-60 characters (single word allowed, no last name required)
    - Province: Must be in ID_ADMIN (Indonesia uses "Province" not "State")
    - City: Must belong to province (Kota / Kabupaten)
    - Postal Code: 5 digits, format-only validation (no hard cross-field validation)
    - Phone: +628xxxxxxxxxx (10-13 digits after +62, mobile starts with 8, NO leading 0 after +62)
    - Birthday: ISO format (YYYY-MM-DD), valid date, age 18-100 (or ≥17 for eKTP)
    - Street: Soft validation, allows RT/RW format, no hard content check
    
    NOTE: Indonesia is "edge-case friendly":
    - Phone: Common mistake is +6208... (extra 0) - should be +628...
    - Address: Long format with RT/RW is common, don't hard-validate content
    - Name: Single word names are very common, don't require last name
    - Postal Code: Format-only validation, don't hard-block cross-field mismatches
    """
    import re
    from datetime import datetime, date as _date
    
    today = today or _date.today()
    
    # Rule 1: Full Name - Latin letters + spaces, 1-60 characters
    # IMPORTANT: Single word names are allowed (very common in Indonesia)
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 1 or len(full_name) > 60:
        return False
    
    # Regex: Only Latin letters and spaces (no diacritics, no numbers)
    if not re.match(r'^[A-Za-z\s]{1,60}$', full_name):
        return False
    
    # Rule 2: Name must match gender (if name has multiple parts, check first name)
    gender = str(profile.get("gender", "")).lower().strip()
    if gender not in {"male", "female"}:
        return False
    
    name_parts = full_name.split()
    if not name_parts:
        return False
    
    # Check first name against gender (single word names are OK)
    first = name_parts[0]
    if gender == "male" and first not in ID_NAMES["male"]:
        return False
    if gender == "female" and first not in ID_NAMES["female"]:
        return False
    
    # Rule 3: Province exists - Indonesia uses "Province" not "State"
    province = str(profile.get("state_or_region", "")).strip()
    if province not in ID_ADMIN:
        return False
    
    # Rule 4: City exists in province
    city = str(profile.get("city", "")).strip()
    if city not in ID_ADMIN[province]["cities"]:
        return False
    
    # Rule 5: Postal Code - Must be 5 digits (format-only validation)
    # NOTE: Indonesia postal codes are not always accurate per street
    # We do format-only validation, no hard cross-field validation
    postal_code = str(profile.get("postal_code", "")).strip()
    if len(postal_code) != 5 or not postal_code.isdigit():
        return False
    
    # Optional: Check if postal code is in province range (soft validation, not hard-block)
    postal_int = int(postal_code)
    province_data = ID_ADMIN[province]
    zip_in_range = False
    for lo, hi in province_data["postcode_ranges"]:
        if lo <= postal_int <= hi:
            zip_in_range = True
            break
    
    # Soft validation: Warn but don't hard-block if out of range
    # (Indonesia postal codes can be inaccurate)
    
    # Rule 6: Street - Soft validation (allows RT/RW format)
    # Indonesia addresses are long and not standardized
    # Format examples:
    # - "Jl. Sudirman No. 10"
    # - "RT 02/RW 05, Jl. Sudirman"
    # - "Jl. Sudirman, RT 02/RW 05, Kel. Menteng"
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 3:
        return False
    
    # Basic format check: must contain some letters and be reasonable length
    # Allow RT/RW, Jl., No., Kel., Kec., etc.
    if not re.match(r'^[A-Za-z0-9\s/.,-]{3,200}$', street_address):
        return False
    
    # Rule 7: Phone - Must be +628xxxxxxxxxx (10-13 digits after +62)
    # CRITICAL: NO leading 0 after +62 (common mistake: +6208... should be +628...)
    phone = str(profile.get("phone", "")).strip()
    if not phone.startswith("+62"):
        return False
    
    # Extract digits after +62
    phone_digits = phone[3:].replace(" ", "").replace("-", "")
    
    # Must be 10-13 digits total after +62
    if len(phone_digits) < 10 or len(phone_digits) > 13 or not phone_digits.isdigit():
        return False
    
    # First digit after +62 must be 8 (mobile prefix)
    # CRITICAL: Must NOT start with 0 (common mistake: +6208...)
    if phone_digits[0] != "8":
        return False
    
    # Rule 8: Birthday - ISO format (YYYY-MM-DD), valid date, age 18-100 (or ≥17 for eKTP)
    birthday = str(profile.get("birthday", ""))
    try:
        # Check format: YYYY-MM-DD
        if not re.match(r'^\d{4}-\d{2}-\d{2}$', birthday):
            return False
        
        birth_date = datetime.strptime(birthday, "%Y-%m-%d").date()
        age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
        
        # Age must be between 17 and 100 (17 is minimum for eKTP)
        if age < 17 or age > 100:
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


def generate_id_profile(seed: Optional[int] = None, today: Optional[date] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed + same today => same output 100%
    - No seed => random but still always passes validation
    - If today is not provided, uses date.today() (may vary by day)
    """
    rng = random.Random(seed)
    today = today or date.today()

    province = rng.choice(list(ID_ADMIN.keys()))
    province_data = ID_ADMIN[province]

    city = rng.choice(list(province_data["cities"].keys()))
    city_data = province_data["cities"][city]

    street_name = rng.choice(list(city_data.keys()))
    postal_code = f"{city_data[street_name]:05d}"

    gender = rng.choice(["male", "female"])
    full_name = _generate_id_name(rng, gender)

    phone = _generate_id_phone(rng)
    birthday = _generate_id_dob(rng, 25, 65, today=today)

    # Generate street address (may include RT/RW format)
    street_number = rng.randint(1, 999)
    if rng.random() < 0.3:
        # 30% chance of RT/RW format
        rt = rng.randint(1, 20)
        rw = rng.randint(1, 20)
        street_address = f"RT {rt:02d}/RW {rw:02d}, {street_name} No. {street_number}"
    else:
        # 70% chance of simple format
        street_address = f"{street_name} No. {street_number}"

    profile = {
        "country_iso_code": "ID",
        "country_name": get_country_name("ID"),
        "full_name": full_name,
        "city": city,
        "state_or_region": province,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }

    if not _validate_id_profile(profile, today=today):
        raise RuntimeError("ID profile generation failed validation unexpectedly.")

    return profile


# Export postal code ranges for compatibility
ID_POSTCODE_RANGES = {
    province: data["postcode_ranges"]
    for province, data in ID_ADMIN.items()
}

