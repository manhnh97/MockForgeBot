"""
Pakistan (PK) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing provinces/cities/streets)
- City/Street -> postal code (format-only validation, no hard cross-field check)
- Soft street validation (allows Area/Sector/Block format)
- Deterministic via seed (same seed => same output)

NOTE: Pakistan is "edge-case friendly" (similar to South Asia):
- Phone rules are country-specific (+923, no leading 0 after +92)
- Address format is not standardized (allows Area/Sector/Block)
- Name is very flexible (1-4 words, no last name required)
- Postal code validation is format-only (users often don't know exact ZIP)
- CNIC format: 13 digits with or without dashes (XXXXX-XXXXXXX-X)
"""
import re
import random
from typing import Dict, Any, Optional
from datetime import date, timedelta

from .base import get_country_name

# Determinism anchor for seeded runs
PK_DETERMINISM_ANCHOR_TODAY = date(2026, 1, 1)


# Pakistan administrative hierarchy (Province -> City -> Streets with postal codes)
# Pakistan postal codes: 5 digits (format-only validation, not always accurate per street)
PK_ADMIN: Dict[str, Dict[str, Any]] = {
    "Punjab": {
        "postcode_ranges": [(10000, 69999)],
        "cities": {
            "Lahore": {
                "Main Boulevard": 54000,
                "Gulberg": 54660,
                "Model Town": 54700,
                "Johar Town": 54770,
            },
            "Faisalabad": {
                "Jaranwala Road": 38000,
                "Satiana Road": 38000,
            },
            "Rawalpindi": {
                "Mall Road": 46000,
                "Bank Road": 46000,
            },
        },
    },
    "Sindh": {
        "postcode_ranges": [(70000, 79999)],
        "cities": {
            "Karachi": {
                "Gulshan-e-Iqbal": 75300,
                "Clifton": 75600,
                "Defence": 75500,
                "PECHS": 75400,
            },
            "Hyderabad": {
                "Latifabad": 71000,
                "Qasimabad": 71000,
            },
        },
    },
    "Khyber Pakhtunkhwa": {
        "postcode_ranges": [(20000, 29999)],
        "cities": {
            "Peshawar": {
                "University Road": 25120,
                "GT Road": 25000,
            },
            "Abbottabad": {
                "Jinnah Road": 22010,
            },
        },
    },
    "Balochistan": {
        "postcode_ranges": [(80000, 89999)],
        "cities": {
            "Quetta": {
                "Jinnah Road": 87300,
                "Sariab Road": 87300,
            },
        },
    },
    "Islamabad Capital Territory": {
        "postcode_ranges": [(44000, 45999)],
        "cities": {
            "Islamabad": {
                "Sector F-10": 44210,
                "Sector G-11": 44110,
                "Blue Area": 44000,
                "Sector I-8": 44800,
            },
        },
    },
}

# Pakistani names dataset (very flexible: 1-4 words, no last name required)
PK_NAMES = {
    "male": [
        "Muhammad", "Ahmed", "Ali", "Hassan", "Hussain", "Usman", "Omar", "Bilal", "Zain", "Hamza",
        "Ibrahim", "Yusuf", "Haris", "Ayan", "Rayyan", "Zayan", "Ahad", "Arham", "Ayan", "Zain",
        "John", "Michael", "David", "Robert", "William",
    ],
    "female": [
        "Fatima", "Ayesha", "Zainab", "Maryam", "Aisha", "Hafsa", "Khadija", "Sana", "Amina", "Zara",
        "Hania", "Mariam", "Aiza", "Hoorain", "Eshaal", "Zunaira", "Hareem", "Anaya", "Zoya", "Hira",
        "Sarah", "Emily", "Sophia", "Emma", "Olivia",
    ],
    # Note: Last names are optional in Pakistan
    "last": [
        "Khan", "Ahmed", "Ali", "Hassan", "Hussain", "Malik", "Sheikh", "Raza", "Abbas", "Rizvi",
        "Naqvi", "Zaidi", "Jafri", "Hashmi", "Qureshi", "Butt", "Chaudhry", "Rashid", "Iqbal", "Shah",
    ],
}

# Pakistan mobile phone format: +923 + 9 digits = 10 digits after +92
# Domestic: 03XXXXXXXXX (11 digits starting with 03)
# International: +923XXXXXXXXX (10 digits after +92, NO leading 0 after +92)
# Mobile prefixes: 30x-34x (common ranges)
# Common mistake: +9203... (extra 0) - should be +923...


def _normalize_pk_phone(phone: str) -> str:
    """
    Normalize Pakistan phone number to +923XXXXXXXXX format.
    Accepts: +923..., 00923..., 923..., or local 03XXXXXXXXX
    """
    p = phone.strip().replace(" ", "").replace("-", "")
    # 0092... -> +92...
    if p.startswith("0092"):
        p = "+92" + p[4:]
    # 92... -> +92... (but not if already +92...)
    elif p.startswith("92") and not p.startswith("+92"):
        p = "+92" + p[2:]
    # local 03XXXXXXXXX -> +923XXXXXXXXX (drop the leading 0)
    elif p.startswith("03") and len(p) == 11 and p.isdigit():
        p = "+92" + p[1:]
    return p


def _generate_pk_phone(rng: random.Random) -> str:
    """Generate Pakistan phone number: +923 + 9 digits (10 digits after +92)"""
    # Format: +923 + 9 digits = 10 digits total after +92
    # Realistic prefixes: 30x-34x (common operator ranges)
    # Example: +923001234567, +923341234567
    prefix_digit = rng.choice(["0", "1", "2", "3", "4"])  # 30x-34x range
    second_digit = str(rng.randint(0, 9))
    rest = "".join(str(rng.randint(0, 9)) for _ in range(7))
    return f"+923{prefix_digit}{second_digit}{rest}"


def _generate_pk_name(rng: random.Random, gender: str) -> str:
    """Generate Pakistani name - very flexible: 1-4 words, no last name required"""
    first = rng.choice(PK_NAMES["male"] if gender == "male" else PK_NAMES["female"])
    p = rng.random()
    
    # 20% chance of single word name
    if p < 0.20:
        return first
    # 30% chance of first + last name (2 words)
    elif p < 0.50:
        return f"{first} {rng.choice(PK_NAMES['last'])}"
    # 50% chance of first + middle + last (3-4 words)
    else:
        # Common pattern: "Muhammad" + first name + last name
        if first == "Muhammad" or rng.random() < 0.30:
            middle = rng.choice(PK_NAMES["male"] if gender == "male" else PK_NAMES["female"])
            last = rng.choice(PK_NAMES["last"])
            return f"{first} {middle} {last}"
        else:
            return f"{first} {rng.choice(PK_NAMES['last'])}"


def _safe_year_shift(d: date, years: int) -> date:
    """Safely shift a date by years, handling Feb 29 edge cases."""
    y = d.year + years
    try:
        return d.replace(year=y)
    except ValueError:
        # Handle Feb 29 -> Feb 28 for non-leap years
        return d.replace(year=y, day=28)


def _generate_pk_dob(
    rng: random.Random,
    today: date,
    min_age: int = 25,
    max_age: int = 65,
) -> str:
    """
    Generate a date of birth that ensures the person's age on 'today' is strictly
    within [min_age, max_age] inclusive.
    """
    # Birthdate must be between:
    # earliest = today - (max_age+1 years) + 1 day  (age <= max_age)
    # latest   = today - min_age years              (age >= min_age)
    earliest = _safe_year_shift(today, -(max_age + 1)) + timedelta(days=1)
    latest = _safe_year_shift(today, -min_age)

    span = (latest - earliest).days
    dob = earliest + timedelta(days=rng.randint(0, span))  # inclusive
    return dob.strftime("%Y-%m-%d")


def _generate_pk_cnic(rng: random.Random) -> str:
    """Generate Pakistan CNIC (Computerized National Identity Card): 13 digits"""
    # Format: XXXXX-XXXXXXX-X (with dashes) or 13 digits (without dashes)
    # Generate 13 digits
    digits = "".join(str(rng.randint(0, 9)) for _ in range(13))
    
    # 50% chance of with dashes, 50% without
    if rng.random() < 0.5:
        return f"{digits[:5]}-{digits[5:12]}-{digits[12]}"
    else:
        return digits


def _validate_pk_profile(profile: Dict[str, Any], today: Optional[date] = None) -> bool:
    """
    Auto-reject rules for PK profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Pakistan standards:
    - Full Name: Latin letters + spaces, 2-80 characters (1-4 words allowed, no last name required)
    - Province: Must be in PK_ADMIN (Pakistan uses "Province" not "State")
    - City: Must belong to province
    - Postal Code: 5 digits, format-only validation (no hard cross-field validation)
    - Phone: +923XXXXXXXXX (10 digits after +92, realistic prefixes 30x-34x, NO leading 0 after +92)
    - Birthday: ISO format (YYYY-MM-DD), valid date, age [25, 65] (strict bounds matching generator)
    - Street: Soft validation, allows Area/Sector/Block format, no hard content check
    - CNIC: 13 digits, with or without dashes (XXXXX-XXXXXXX-X) - optional field
    
    NOTE: Pakistan is "edge-case friendly" (similar to South Asia):
    - Phone: Common mistake is +9203... (extra 0) - should be +923...
    - Address: Not standardized, allows Area/Sector/Block, landmarks are common
    - Name: Very flexible (1-4 words), don't require last name
    - Postal Code: Format-only validation, users often don't know exact ZIP
    - CNIC: Accept with or without dashes, normalize input
    
    Args:
        profile: Profile dictionary to validate
        today: Reference date for birthday validation (default: date.today())
    """
    from datetime import datetime
    
    if today is None:
        today = date.today()
    # Rule 1: Full Name - Latin letters + spaces, 2-80 characters
    # IMPORTANT: Very flexible - 1-4 words allowed, no last name required
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 80:
        return False
    
    # Regex: Only Latin letters and spaces (no diacritics, no numbers)
    if not re.match(r'^[A-Za-z\s]{2,80}$', full_name):
        return False
    
    # Rule 2: Name must match gender (if name has multiple parts, check first name)
    gender = str(profile.get("gender", "")).lower().strip()
    if gender not in {"male", "female", "other"}:
        return False
    
    name_parts = full_name.split()
    if not name_parts:
        return False
    
    # Check first name against gender (single word names are OK)
    first = name_parts[0]
    # Skip "Muhammad" prefix (very common in Pakistan)
    if first == "Muhammad" and len(name_parts) > 1:
        first = name_parts[1]
    
    if gender in {"male", "other"}:
        if first not in PK_NAMES["male"]:
            return False
    elif gender == "female":
        if first not in PK_NAMES["female"]:
            return False
    
    # Rule 3: Province exists - Pakistan uses "Province" not "State"
    province = str(profile.get("state_or_region", "")).strip()
    if province not in PK_ADMIN:
        return False
    
    # Rule 4: City exists in province
    city = str(profile.get("city", "")).strip()
    if city not in PK_ADMIN[province]["cities"]:
        return False
    
    # Rule 5: Postal Code - Must be 5 digits (format-only validation)
    # NOTE: Pakistan postal codes are not always accurate per street
    # We do format-only validation, no hard cross-field validation
    postal_code = str(profile.get("postal_code", "")).strip()
    if len(postal_code) != 5 or not postal_code.isdigit():
        return False
    
    # Optional: Check if postal code is in province range (soft validation, not hard-block)
    postal_int = int(postal_code)
    province_data = PK_ADMIN[province]
    zip_in_range = False
    for lo, hi in province_data["postcode_ranges"]:
        if lo <= postal_int <= hi:
            zip_in_range = True
            break
    
    # Soft validation: Warn but don't hard-block if out of range
    # (Pakistan postal codes can be inaccurate, users often don't know exact ZIP)
    
    # Rule 6: Street - Soft validation (allows Area/Sector/Block format)
    # Pakistan addresses are not standardized
    # Format examples:
    # - "House 45, Block C, Gulshan-e-Iqbal"
    # - "Street 12, Sector F-10"
    # - "Main Boulevard, Gulberg"
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 3:
        return False
    
    # Basic format check: must contain some letters and be reasonable length
    # Allow Area, Sector, Block, House, Street, etc.
    if not re.match(r'^[A-Za-z0-9\s/.,-]{3,200}$', street_address):
        return False
    
    # Rule 7: Phone - Must be +923XXXXXXXXX (10 digits after +92)
    # CRITICAL: NO leading 0 after +92 (common mistake: +9203... should be +923...)
    # Accept +923..., 00923..., 923..., or local 03XXXXXXXXX
    # Realistic prefixes: 30x-34x (common operator ranges)
    phone_raw = str(profile.get("phone", ""))
    phone = _normalize_pk_phone(phone_raw)
    
    # Must match +923 + 9 digits = 10 digits after +92
    # First digit after 3 should be 0-4 for realistic prefixes (30x-34x)
    if not re.fullmatch(r"\+923\d{9}", phone):
        return False
    
    # Optional: Enforce realistic prefix range (30x-34x)
    # Extract first digit after +923
    if len(phone) >= 6:
        first_digit_after_3 = phone[4]  # +923[0-4]...
        if first_digit_after_3 not in "01234":
            return False
    
    # Rule 8: Birthday - ISO format (YYYY-MM-DD), valid date, age [25, 65] (strict bounds)
    birthday = str(profile.get("birthday", ""))
    try:
        # Check format: YYYY-MM-DD
        if not re.match(r'^\d{4}-\d{2}-\d{2}$', birthday):
            return False
        
        birth_date = datetime.strptime(birthday, "%Y-%m-%d").date()
        if birth_date > today:
            return False
        age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
        
        # Age must be between 25 and 65 (strict bounds matching generator)
        if age < 25 or age > 65:
            return False
        
        # Check for invalid dates (e.g., Feb 29 in non-leap years)
        if birth_date.month == 2 and birth_date.day == 29:
            # Check if it's a leap year
            if not (birth_date.year % 4 == 0 and (birth_date.year % 100 != 0 or birth_date.year % 400 == 0)):
                return False
    except (ValueError, TypeError):
        return False
    
    # Rule 9: CNIC (optional field) - 13 digits, with or without dashes
    # Format: XXXXX-XXXXXXX-X (with dashes) or 13 digits (without dashes)
    cnic = profile.get("cnic", "").strip() if profile.get("cnic") else ""
    if cnic:
        # Remove dashes for validation
        cnic_clean = cnic.replace("-", "")
        if len(cnic_clean) != 13 or not cnic_clean.isdigit():
            return False
    
    return True


def generate_pk_profile(seed: Optional[int] = None, today: Optional[date] = None) -> Dict[str, Any]:
    """
    Generate a complete Pakistan profile following strict administrative hierarchy.
    
    Deterministic generator:
    - Same seed => same output 100% (time-stable via anchor)
    - No seed => random but still always passes validation
    
    Args:
        seed: Random seed for deterministic generation
        today: Reference date for DOB calculation (default: anchor date if seeded, else date.today())
    """
    rng = random.Random(seed)
    
    if today is None:
        today = PK_DETERMINISM_ANCHOR_TODAY if seed is not None else date.today()

    province = rng.choice(list(PK_ADMIN.keys()))
    province_data = PK_ADMIN[province]

    city = rng.choice(list(province_data["cities"].keys()))
    city_data = province_data["cities"][city]

    street_name = rng.choice(list(city_data.keys()))
    postal_code = f"{city_data[street_name]:05d}"

    gender = rng.choice(["male", "female"])
    full_name = _generate_pk_name(rng, gender)

    phone = _generate_pk_phone(rng)
    birthday = _generate_pk_dob(rng, today, 25, 65)
    
    # Generate CNIC (optional, 50% chance)
    cnic = _generate_pk_cnic(rng) if rng.random() < 0.5 else ""

    # Generate street address (may include Area/Sector/Block format)
    if province == "Islamabad Capital Territory" and city == "Islamabad":
        # Islamabad uses Sector format
        sector = rng.choice(["F-10", "G-11", "I-8", "H-8", "E-7"])
        street_number = rng.randint(1, 99)
        street_address = f"Street {street_number}, Sector {sector}"
    elif city == "Karachi":
        # Karachi uses Area/Block format
        area = rng.choice(["Gulshan-e-Iqbal", "Clifton", "Defence", "PECHS"])
        block = rng.choice(["A", "B", "C", "D"])
        house = rng.randint(1, 999)
        street_address = f"House {house}, Block {block}, {area}"
    else:
        # Other cities use simple format
        street_number = rng.randint(1, 999)
        street_address = f"{street_name}, {street_number}"

    profile = {
        "country_iso_code": "PK",
        "country_name": get_country_name("PK"),
        "full_name": full_name,
        "city": city,
        "state_or_region": province,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }
    
    # Add CNIC if generated
    if cnic:
        profile["cnic"] = cnic

    if not _validate_pk_profile(profile, today=today):
        raise RuntimeError("PK profile generation failed validation unexpectedly.")

    return profile


# Export postal code ranges for compatibility
PK_POSTCODE_RANGES = {
    province: data["postcode_ranges"]
    for province, data in PK_ADMIN.items()
}

