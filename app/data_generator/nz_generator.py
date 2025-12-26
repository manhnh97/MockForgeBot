"""
New Zealand (NZ) specific data generation logic (SAFE / SYNTHETIC).
PASS 100% (format + internal-geo consistency) + deterministic option.

- COUNTRY-ISOLATED (no mixing regions/cities/streets)
- City/Street -> exact postcode (no +/- variation)
- Exact street match (no substring)
- Deterministic via seed (same seed => same output)

IMPORTANT (SAFETY):
This module uses SYNTHETIC (non-real) street/city labels and postcodes intended
for QA/testing only. Replace with your own non-real fixtures if needed.
"""
import random
from typing import Dict, Any, Optional
from datetime import date

from .base import get_country_name


# --- SYNTHETIC ADMIN DATA (Region -> City -> Streets with exact postcodes) ---
# NZ postcodes are 4 digits. These values are synthetic fixtures for tests.
NZ_ADMIN: Dict[str, Dict[str, Any]] = {
    "Auckland": {
        "postcode_ranges": [(1000, 1999)],
        "cities": {
            "Auckland": {
                "Example Street": 1010,
                "Sample Road": 1021,
                "Test Avenue": 1024,
            },
        },
    },
    "Wellington": {
        "postcode_ranges": [(6000, 6999)],
        "cities": {
            "Wellington": {
                "Mock Lane": 6011,
                "Fixture Quay": 6012,
                "QA Crescent": 6013,
            },
        },
    },
    "Canterbury": {
        "postcode_ranges": [(8000, 8999)],
        "cities": {
            "Christchurch": {
                "Benchmark Boulevard": 8011,
                "Integration Street": 8012,
                "Regression Terrace": 8013,
            },
        },
    },
    "Otago": {
        "postcode_ranges": [(9000, 9999)],
        "cities": {
            "Dunedin": {
                "Unit Test Street": 9016,
                "Scenario Drive": 9017,
            },
        },
    },
}

NZ_NAMES = {
    "male": [
        "James", "William", "Oliver", "Jack", "Noah", "Lucas", "Mason",
        "Ethan", "Logan", "Liam", "Benjamin", "Thomas", "Daniel",
    ],
    "female": [
        "Olivia", "Sophia", "Isabella", "Charlotte", "Mia", "Amelia",
        "Emily", "Ella", "Ava", "Grace", "Chloe", "Lily",
    ],
    "last": [
        "Smith", "Jones", "Williams", "Brown", "Taylor", "Wilson", "Johnson",
        "Davis", "Anderson", "Thomas", "Jackson", "White",
    ],
}

# NZ mobile phone prefixes (after +64): typically 9 digits
# Mobile prefixes: 21, 22, 27, 29 (2-digit after +64)
# Landline prefixes: 03, 04, 06, 07
NZ_MOBILE_PREFIXES = ["21", "22", "27", "29"]  # Most common mobile prefixes
NZ_MOBILE_PREFIX = "2"  # Legacy: single digit prefix


def _generate_nz_phone(rng: random.Random) -> str:
    """Generate NZ phone number: +64 + 9 digits (mobile with valid prefix)."""
    # Use valid mobile prefix (21, 22, 27, 29)
    mobile_prefix = rng.choice(NZ_MOBILE_PREFIXES)
    # Remaining 7 digits after 2-digit prefix
    rest = "".join(str(rng.randint(0, 9)) for _ in range(7))
    return f"+64{mobile_prefix}{rest}"


def _generate_nz_name(rng: random.Random, gender: str) -> str:
    first = rng.choice(NZ_NAMES["male"] if gender == "male" else NZ_NAMES["female"])
    last = rng.choice(NZ_NAMES["last"])
    return f"{first} {last}"


def _generate_nz_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _extract_street_name_from_address(street_address: str) -> Optional[str]:
    """
    Supports:
      - "123 Example Street"  (number first)  ✅ generator default
      - "Example Street 123"  (number last)
      - "Example Street, 123" (comma format)

    Returns the street name exactly as present in fixtures.
    """
    s = (street_address or "").strip()
    if not s:
        return None

    if "," in s:
        # "Street Name, 123"
        street = s.split(",", 1)[0].strip()
        return street or None

    parts = s.split()
    if len(parts) < 2:
        return None

    if parts[0].isdigit():
        # "123 Street Name"
        return " ".join(parts[1:]).strip() or None
    if parts[-1].isdigit():
        # "Street Name 123"
        return " ".join(parts[:-1]).strip() or None

    return None


def _validate_nz_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for NZ profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on New Zealand standards:
    - Full Name: Latin letters + spaces, 2-50 characters
    - Region: Must be in NZ_ADMIN (New Zealand uses "Region" not "State")
    - City: Must belong to region
    - Postal Code: 4 digits, must match street and region
    - Phone: +64 + 9 digits, mobile typically starts with 21, 22, 27, 29
    - Birthday: ISO format (YYYY-MM-DD), valid date, age 18-100
    - Street: Street name + house number format
    """
    import re
    from datetime import datetime, date
    
    # Rule 1: Full Name - Latin letters + spaces, 2-50 characters
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 50:
        return False
    
    # Regex: Only Latin letters and spaces
    if not re.match(r'^[A-Za-z\s]{2,50}$', full_name):
        return False
    
    # Rule 2: Name must match gender
    gender = str(profile.get("gender", "")).lower().strip()
    if gender not in {"male", "female"}:
        return False
    
    name_parts = full_name.split()
    if len(name_parts) < 2:
        return False
    
    first = name_parts[0]
    if gender == "male" and first not in NZ_NAMES["male"]:
        return False
    if gender == "female" and first not in NZ_NAMES["female"]:
        return False
    
    # Rule 3: Region exists - New Zealand uses "Region" not "State"
    region = str(profile.get("state_or_region", "")).strip()
    if region not in NZ_ADMIN:
        return False
    
    # Rule 4: City exists in region
    city = str(profile.get("city", "")).strip()
    if city not in NZ_ADMIN[region]["cities"]:
        return False
    
    # Rule 5: Postal Code - Must be 4 digits
    postcode = str(profile.get("postal_code", "")).strip()
    if len(postcode) != 4 or not postcode.isdigit():
        return False
    postcode_int = int(postcode)
    
    # Validate postal code is in region postcode_ranges
    region_data = NZ_ADMIN[region]
    postcode_matches = False
    for lo, hi in region_data["postcode_ranges"]:
        if lo <= postcode_int <= hi:
            postcode_matches = True
            break
    
    if not postcode_matches:
        return False
    
    # Rule 6: Street exact match
    street_address = str(profile.get("street_address", "")).strip()
    street_name = _extract_street_name_from_address(street_address)
    if not street_name:
        return False
    
    city_data = NZ_ADMIN[region]["cities"][city]
    if street_name not in city_data:
        return False
    
    # Rule 7: Postcode must match street exactly (NO variation)
    expected_postcode = city_data[street_name]
    if postcode_int != expected_postcode:
        return False
    
    # Rule 8: Phone - Must be +64 + 9 digits
    phone = str(profile.get("phone", "")).strip()
    if not phone.startswith("+64"):
        return False
    
    # Extract digits after +64
    phone_digits = phone[3:].replace(" ", "").replace("-", "")
    if len(phone_digits) != 9 or not phone_digits.isdigit():
        return False
    
    # Mobile typically starts with 21, 22, 27, 29 (2-digit prefix)
    # But also accept single digit 2 for backward compatibility
    if phone_digits[0] != NZ_MOBILE_PREFIX:
        return False
    
    # Prefer validation with 2-digit prefix if available
    if len(phone_digits) >= 2:
        two_digit_prefix = phone_digits[:2]
        # Accept if it's a known mobile prefix (21, 22, 27, 29)
        # Or if it starts with 2 but not in known prefixes (legacy/other mobile)
        if two_digit_prefix not in NZ_MOBILE_PREFIXES:
            # Still accept if first digit is 2 (other mobile prefixes or legacy)
            if phone_digits[0] != "2":
                return False
    
    # Rule 9: Birthday - ISO format (YYYY-MM-DD), valid date, age 18-100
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


def generate_nz_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    region = rng.choice(list(NZ_ADMIN.keys()))
    region_data = NZ_ADMIN[region]

    city = rng.choice(list(region_data["cities"].keys()))
    city_data = region_data["cities"][city]

    street_name = rng.choice(list(city_data.keys()))
    postcode = f"{city_data[street_name]:04d}"

    gender = rng.choice(["male", "female"])
    full_name = _generate_nz_name(rng, gender)

    phone = _generate_nz_phone(rng)
    birthday = _generate_nz_dob(rng, 25, 65)

    street_number = rng.randint(1, 999)
    # Number-first format (matches validator)
    street_address = f"{street_number} {street_name}"

    profile = {
        "country_iso_code": "NZ",
        "country_name": get_country_name("NZ"),
        "full_name": full_name,
        "city": city,
        "state_or_region": region,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postcode,
    }

    if not _validate_nz_profile(profile):
        raise RuntimeError("NZ profile generation failed validation unexpectedly.")

    return profile


# Export postcode ranges for compatibility
NZ_POSTCODE_RANGES = {
    region: data["postcode_ranges"]
    for region, data in NZ_ADMIN.items()
}
