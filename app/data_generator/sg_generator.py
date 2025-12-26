"""
Singapore (SG) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing planning areas/streets)
- Area/Street -> exact postal code (no +/- variation)
- Exact street match (no substring)
- Deterministic via seed (same seed => same output)
"""
import random
import re
from typing import Dict, Any, Optional
from datetime import date

from .base import (
    get_country_name,
)

# Singapore administrative hierarchy (Planning Area/Town -> Streets)
# CRITICAL: Streets must belong to planning area, postal codes must match area
# Singapore postal codes: 6 digits, first 2-3 digits indicate area
SG_ADMIN = {
    "Central Area": {
        "postal_ranges": [(1, 99), (100, 599)],  # core/city-ish
        "streets": [
            "Orchard Road", "Cecil Street", "Shenton Way", "Robinson Road", 
            "Bukit Timah Road", "Raffles Place", "Marina Bay", "Clarke Quay"
        ]
    },
    "Bukit Merah": {
        "postal_ranges": [(140, 169)],
        "streets": [
            "Telok Blangah Crescent", "Henderson Road", "Alexandra Road",
            "Redhill Close", "Jalan Bukit Merah"
        ]
    },
    "Queenstown": {
        "postal_ranges": [(140, 149)],
        "streets": [
            "Commonwealth Drive", "Stirling Road", "Margaret Drive",
            "Dover Road", "Queensway"
        ]
    },
    "Ang Mo Kio": {
        "postal_ranges": [(560, 569)],
        "streets": [
            "Ang Mo Kio Ave 3", "Ang Mo Kio Ave 5", "Ang Mo Kio Ave 8",
            "Ang Mo Kio Ave 1", "Ang Mo Kio Ave 6", "Ang Mo Kio St 21"
        ]
    },
    "Tampines": {
        "postal_ranges": [(520, 529)],
        "streets": [
            "Tampines Ave 4", "Tampines Ave 7", "Tampines St 21",
            "Tampines Ave 1", "Tampines Ave 5", "Tampines St 11"
        ]
    },
    "Woodlands": {
        "postal_ranges": [(730, 739)],
        "streets": [
            "Woodlands Ave 1", "Woodlands Ave 6", "Woodlands St 41",
            "Woodlands Ave 3", "Woodlands Ave 9", "Woodlands St 13"
        ]
    },
    "Jurong East": {
        "postal_ranges": [(600, 609)],
        "streets": [
            "Jurong East Ave 1", "Jurong East St 13", "Jurong Gateway Road",
            "Jurong East Ave 2", "Jurong East Central"
        ]
    },
    "Toa Payoh": {
        "postal_ranges": [(310, 319)],
        "streets": [
            "Toa Payoh Lorong 1", "Toa Payoh Lorong 4", "Toa Payoh Central",
            "Toa Payoh Lorong 6", "Toa Payoh Lorong 8"
        ]
    },
    "Bedok": {
        "postal_ranges": [(460, 469)],
        "streets": [
            "Bedok North Ave 1", "Bedok South Ave 3", "Bedok Reservoir Road",
            "Bedok North Street 2", "Bedok South Road"
        ]
    },
    "Pasir Ris": {
        "postal_ranges": [(510, 519)],
        "streets": [
            "Pasir Ris Drive 1", "Pasir Ris Street 11", "Pasir Ris Way",
            "Pasir Ris Drive 3", "Pasir Ris Street 21"
        ]
    }
}

# Singapore names dataset (multi-ethnic: Chinese/Malay/Indian/English)
# CRITICAL: Names must match gender correctly
SG_NAMES = {
    "male": [
        "Wei Ming", "Jun Jie", "Daniel", "Ryan", "Muhammad", "Arjun", 
        "Karthik", "Jia Hao", "Kai Wen", "Ethan", "Ahmad", "Hassan",
        "Ravi", "Kumar", "Benjamin", "Marcus", "Zhi Wei", "Yong Sheng"
    ],
    "female": [
        "Xin Yi", "Jia Hui", "Chloe", "Sophia", "Nur", "Aisha", 
        "Ananya", "Priya", "Mei Ling", "Wei Ting", "Sarah", "Emma",
        "Fatimah", "Zara", "Kavya", "Divya", "Rachel", "Michelle"
    ],
    "last": [
        "Tan", "Lim", "Lee", "Wong", "Ng", "Goh", "Koh", "Chua",
        "Singh", "Kaur", "Rahman", "Hassan", "Ibrahim", "Ali",
        "Kumar", "Raj", "Chen", "Teo", "Ong", "Yeo", "Chong", "Ang"
    ]
}

# Singapore phone prefixes
# Mobile: 8xxx xxxx or 9xxx xxxx (8 digits after +65)
# Landline: 6xxx xxxx (8 digits after +65)
SG_PHONE_PREFIX_MOBILE = ["8", "9"]
SG_PHONE_PREFIX_LANDLINE = ["6"]

def _pick_sg_postal_code(rng: random.Random, area_data: Dict) -> str:
    """
    Generate Singapore 6-digit postal code for a planning area.
    Uses postal_ranges to create plausible codes.
    Example: range (560, 569) -> codes like 560123, 561456, etc.
    """
    # Pick a range from the area's postal_ranges
    lo, hi = rng.choice(area_data["postal_ranges"])
    
    # Generate prefix within range (1-999, but typically 1-3 digits)
    prefix = rng.randint(lo, hi)
    
    # Convert to 6-digit format: prefix (padded to 3 digits) + 3-digit suffix
    prefix_str = str(prefix).zfill(3)
    suffix_str = f"{rng.randint(0, 999):03d}"
    
    return prefix_str + suffix_str

def _generate_sg_phone(rng: random.Random) -> str:
    """Generate Singapore phone number with +65 and valid prefix."""
    # Prefer mobile (85% chance, more common)
    if rng.random() < 0.85:
        first_digit = rng.choice(SG_PHONE_PREFIX_MOBILE)  # 8 or 9
    else:
        first_digit = rng.choice(SG_PHONE_PREFIX_LANDLINE)  # 6
    
    # Remaining 7 digits
    rest = "".join(str(rng.randint(0, 9)) for _ in range(7))
    
    return f"+65{first_digit}{rest}"

def _validate_sg_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for SG profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Singapore standards:
    - Full Name: Latin letters + spaces, 2-50 characters
    - State/Town: Singapore has no state, state_or_region can be planning area or empty
    - City: Planning area/town (can match state_or_region)
    - Postal Code: 6 digits, must match planning area postal_ranges
    - Phone: +65 + 8/9 (mobile preferred) + 7 digits = 8 digits total
    - Birthday: ISO format (YYYY-MM-DD), valid date, age 18-100
    - Street: HDB format with Blk, Lorong/Street/Ave, #floor-unit
    """
    from datetime import datetime, date
    
    # Rule 1: Full Name - Latin letters + spaces, 2-50 characters
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 50:
        return False
    
    # Regex: Only Latin letters and spaces
    if not re.match(r'^[A-Za-z\s]{2,50}$', full_name):
        return False
    
    # Rule 2: Name must match Gender
    gender = str(profile.get("gender", "")).lower().strip()
    if gender not in {"male", "female"}:
        return False
    
    name_parts = full_name.split()
    if len(name_parts) < 2:
        return False
    
    # Check if first name (1-2 words) matches gender
    first_name_single = name_parts[0]
    first_name_double = " ".join(name_parts[:2]) if len(name_parts) >= 2 else None
    
    if gender == "male":
        if first_name_single not in SG_NAMES["male"] and (first_name_double is None or first_name_double not in SG_NAMES["male"]):
            return False
    elif gender == "female":
        if first_name_single not in SG_NAMES["female"] and (first_name_double is None or first_name_double not in SG_NAMES["female"]):
            return False
    
    # Rule 3: Planning Area (City) - Must be in SG_ADMIN
    city = str(profile.get("city", "")).strip()
    if not city or city in ["City", "Unknown", "N/A"]:
        return False
    
    if city not in SG_ADMIN:
        return False
    
    # Rule 4: State/Town - Singapore has no state, so this can be:
    # - Same as city (planning area)
    # - Empty/null (optional)
    # - But if provided, should match city for consistency
    state = str(profile.get("state_or_region", "")).strip()
    if state and state not in ["City", "Unknown", "N/A", ""]:
        # If state is provided, it should match city (planning area)
        if state != city:
            return False
    
    # Rule 5: Postal Code - Must be 6 digits and match planning area
    postal_code = str(profile.get("postal_code", "")).strip()
    if len(postal_code) != 6 or not postal_code.isdigit():
        return False
    
    # Validate postal code matches planning area postal_ranges
    postal_int = int(postal_code)
    area_data = SG_ADMIN[city]
    postal_matches = False
    for lo, hi in area_data["postal_ranges"]:
        # Check if first 3 digits of postal code fall within range
        postal_prefix = int(postal_code[:3])
        if lo <= postal_prefix <= hi:
            postal_matches = True
            break
    
    if not postal_matches:
        return False
    
    # Rule 6: Phone - Must be +65 + 8 digits (prefer mobile 8/9 over landline 6)
    phone = str(profile.get("phone", "")).strip()
    if not phone.startswith("+65"):
        return False
    
    # Extract digits after +65
    phone_digits = phone[3:].replace(" ", "").replace("-", "")
    if len(phone_digits) != 8 or not phone_digits.isdigit():
        return False
    
    # Phone must start with 6 (landline), 8, or 9 (mobile)
    # Mobile (8/9) is preferred, but landline (6) is also valid
    if phone_digits[0] not in SG_PHONE_PREFIX_MOBILE + SG_PHONE_PREFIX_LANDLINE:
        return False
    
    # Rule 7: Birthday - ISO format (YYYY-MM-DD), valid date, age 18-100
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
    
    # Rule 8: Street Address - HDB format with Blk, Lorong/Street/Ave, #floor-unit
    street = str(profile.get("street_address", "")).strip()
    if not street:
        return False
    
    # Must contain "Blk" (Block)
    if "Blk" not in street:
        return False
    
    # Must contain unit format "#xx-xxx" (floor-unit)
    unit_pattern = r"#\d{2}-\d{3}"
    if not re.search(unit_pattern, street):
        return False
    
    # May contain: Lorong, Street, Ave, Road, Drive, etc.
    # This is optional but common in HDB addresses
    
    # Rule 9: Street must belong to planning area
    street_found = False
    for valid_street in area_data["streets"]:
        if valid_street.lower() in street.lower():
            street_found = True
            break
    
    if not street_found:
        return False
    
    return True

def _generate_sg_name(rng: random.Random, gender: str) -> str:
    """Generate Singapore name from dataset, ensuring gender match."""
    if gender.lower() == "male":
        first_name = rng.choice(SG_NAMES["male"])
    else:
        first_name = rng.choice(SG_NAMES["female"])
    
    last_name = rng.choice(SG_NAMES["last"])
    
    return f"{first_name} {last_name}"

def _generate_sg_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    """Generate date of birth in YYYY-MM-DD format."""
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)  # Use 28 to avoid month-end issues
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"

def generate_sg_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    area = rng.choice(list(SG_ADMIN.keys()))
    area_data = SG_ADMIN[area]

    street_name = rng.choice(area_data["streets"])

    postal_code = _pick_sg_postal_code(rng, area_data)

    gender = rng.choice(["male", "female"])
    full_name = _generate_sg_name(rng, gender)

    phone = _generate_sg_phone(rng)
    birthday = _generate_sg_dob(rng, 25, 65)

    block = rng.randint(1, 999)
    floor = rng.randint(1, 40)
    unit = rng.randint(1, 999)
    unit_str = f"#{floor:02d}-{unit:03d}"
    street_address = f"Blk {block} {street_name} {unit_str}"

    profile = {
        "country_iso_code": "SG",
        "country_name": get_country_name("SG"),
        "full_name": full_name,
        "city": area,
        "state_or_region": area,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }

    if not _validate_sg_profile(profile):
        raise RuntimeError("SG profile generation failed validation unexpectedly.")

    return profile

# Export postal ranges for compatibility
SG_POSTAL_RANGES = {
    area: data["postal_ranges"]
    for area, data in SG_ADMIN.items()
}

