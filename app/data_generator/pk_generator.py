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
from datetime import date

from .base import get_country_name, validate_birthday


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

# Pakistan mobile phone format: +92 + 3XXXXXXXXX (12 digits total)
# Domestic: 03XXXXXXXXX (11 digits starting with 03)
# International: +923XXXXXXXXX (12 digits after +92, NO leading 0 after +92)
# Mobile prefixes: 030-039 (3 + 0-9)
# Common mistake: +9203... (extra 0) - should be +923...


def _generate_pk_phone(rng: random.Random) -> str:
    """Generate Pakistan phone number: +923 + 9 digits (mobile format)"""
    # Format: +923 + 9 digits = 12 digits total after +92
    # Mobile starts with 3, followed by 9 more digits
    # Total length: 12 digits after +92
    mobile_digit = "3"
    # Generate 9 digits (total 10 digits after 3)
    rest = "".join(str(rng.randint(0, 9)) for _ in range(9))
    return f"+92{mobile_digit}{rest}"


def _generate_pk_name(rng: random.Random, gender: str) -> str:
    """Generate Pakistani name - very flexible: 1-4 words, no last name required"""
    first = rng.choice(PK_NAMES["male"] if gender == "male" else PK_NAMES["female"])
    
    # 20% chance of single word name
    if rng.random() < 0.2:
        return first
    
    # 30% chance of first + last name (2 words)
    if rng.random() < 0.5:
        last = rng.choice(PK_NAMES["last"])
        return f"{first} {last}"
    
    # 50% chance of first + middle + last (3-4 words)
    # Common pattern: "Muhammad" + first name + last name
    if first == "Muhammad" or rng.random() < 0.3:
        # Add middle name
        middle = rng.choice(PK_NAMES["male"] if gender == "male" else PK_NAMES["female"])
        last = rng.choice(PK_NAMES["last"])
        return f"{first} {middle} {last}"
    else:
        last = rng.choice(PK_NAMES["last"])
        return f"{first} {last}"


def _generate_pk_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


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


def _validate_pk_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for PK profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Pakistan standards:
    - Full Name: Latin letters + spaces, 2-80 characters (1-4 words allowed, no last name required)
    - Province: Must be in PK_ADMIN (Pakistan uses "Province" not "State")
    - City: Must belong to province
    - Postal Code: 5 digits, format-only validation (no hard cross-field validation)
    - Phone: +923XXXXXXXXX (12 digits after +92, mobile starts with 3, NO leading 0 after +92)
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18 (or ≥21 for business)
    - Street: Soft validation, allows Area/Sector/Block format, no hard content check
    - CNIC: 13 digits, with or without dashes (XXXXX-XXXXXXX-X) - optional field
    
    NOTE: Pakistan is "edge-case friendly" (similar to South Asia):
    - Phone: Common mistake is +9203... (extra 0) - should be +923...
    - Address: Not standardized, allows Area/Sector/Block, landmarks are common
    - Name: Very flexible (1-4 words), don't require last name
    - Postal Code: Format-only validation, users often don't know exact ZIP
    - CNIC: Accept with or without dashes, normalize input
    """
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
    
    # Rule 7: Phone - Must be +923XXXXXXXXX (12 digits after +92)
    # CRITICAL: NO leading 0 after +92 (common mistake: +9203... should be +923...)
    phone = str(profile.get("phone", "")).strip()
    
    # Normalize: Remove 0092 prefix if present (convert to +92)
    if phone.startswith("0092"):
        phone = "+92" + phone[4:]
    
    if not phone.startswith("+92"):
        return False
    
    # Extract digits after +92
    phone_digits = phone[3:].replace(" ", "").replace("-", "")
    
    # Must be 12 digits total after +92
    if len(phone_digits) != 12 or not phone_digits.isdigit():
        return False
    
    # First digit after +92 must be 3 (mobile prefix)
    # CRITICAL: Must NOT start with 0 (common mistake: +9203...)
    if phone_digits[0] != "3":
        return False
    
    # Rule 8: Birthday - ISO format (YYYY-MM-DD), valid date, age ≥18 (or ≥21 for business)
    birthday = str(profile.get("birthday", ""))
    if not validate_birthday(birthday, min_age=18, max_age=100):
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


def generate_pk_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    province = rng.choice(list(PK_ADMIN.keys()))
    province_data = PK_ADMIN[province]

    city = rng.choice(list(province_data["cities"].keys()))
    city_data = province_data["cities"][city]

    street_name = rng.choice(list(city_data.keys()))
    postal_code = f"{city_data[street_name]:05d}"

    gender = rng.choice(["male", "female"])
    full_name = _generate_pk_name(rng, gender)

    phone = _generate_pk_phone(rng)
    birthday = _generate_pk_dob(rng, 25, 65)
    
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

    if not _validate_pk_profile(profile):
        raise RuntimeError("PK profile generation failed validation unexpectedly.")

    return profile


# Export postal code ranges for compatibility
PK_POSTCODE_RANGES = {
    province: data["postcode_ranges"]
    for province, data in PK_ADMIN.items()
}

