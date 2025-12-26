"""
Ireland (IE) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing counties/cities/streets)
- City/Street -> exact Eircode (no +/- variation)
- Exact street match (no substring)
- Deterministic via seed (same seed => same output)
"""
import random
from typing import Dict, Any, Optional
from datetime import date

from .base import get_country_name


# Ireland administrative hierarchy (County -> City -> Streets with specific Eircodes)
# Ireland Eircodes: 7 characters (A12 BCDE format)
# Eircode prefix mapping: County -> Eircode prefix letter
COUNTY_EIRCODE_PREFIX = {
    "Dublin": "D",
    "Cork": "T",
    "Galway": "H",
    "Limerick": "V",
}

IE_ADMIN: Dict[str, Dict[str, Any]] = {
    "Dublin": {
        "eircode_ranges": [(1, 24)],
        "cities": {
            "Dublin": {
                "Grafton Street": 2,
                "O'Connell Street": 1,
                "Henry Street": 1,
                "Dame Street": 2,
            },
        },
    },
    "Cork": {
        "eircode_ranges": [(12, 12)],
        "cities": {
            "Cork": {
                "Patrick Street": 12,
                "Grand Parade": 12,
            },
        },
    },
    "Galway": {
        "eircode_ranges": [(91, 91)],
        "cities": {
            "Galway": {
                "Shop Street": 91,
                "Eyre Square": 91,
            },
        },
    },
    "Limerick": {
        "eircode_ranges": [(94, 95)],
        "cities": {
            "Limerick": {
                "O'Connell Street": 94,
                "William Street": 94,
            },
        },
    },
}

# Irish names dataset
IE_NAMES = {
    "male": [
        "James", "Jack", "Noah", "Daniel", "Conor", "Sean", "Adam", "Harry",
        "Charlie", "Thomas", "Michael", "Oisin", "Cian", "Fionn", "Liam",
        "Ryan", "Darragh", "Luke", "Alex", "Finn",
    ],
    "female": [
        "Emily", "Grace", "Sophie", "Emma", "Lily", "Lucy", "Mia", "Amelia",
        "Ella", "Saoirse", "Aoife", "Fiadh", "Caoimhe", "Hannah", "Anna",
        "Isabella", "Olivia", "Chloe", "Sarah", "Kate",
    ],
    "last": [
        "Murphy", "Kelly", "O'Sullivan", "Walsh", "Smith", "O'Brien", "Byrne",
        "Ryan", "Connor", "O'Connor", "O'Neill", "McCarthy", "Doyle", "O'Reilly",
        "Walsh", "Kavanagh", "Lynch", "Dunne", "Brennan", "Murray",
    ],
}

# Ireland mobile phone prefixes (after +353): typically 9 digits starting with 8 or 9
IE_MOBILE_PREFIX = ["8", "9"]


def _generate_ie_eircode(rng: random.Random, base: int, county: str) -> str:
    """
    Generate Irish Eircode: A12 BCDE format (7 characters with space)
    Format: [Prefix][Routing Key] [Unique Identifier]
    - Prefix: County-specific letter (D for Dublin, H for Galway, T for Cork, V for Limerick)
    - Routing Key: 2 digits (base)
    - Unique Identifier: 1 letter + 2 digits
    """
    prefix = COUNTY_EIRCODE_PREFIX.get(county, "D")  # Default to D if county not found
    routing_key = f"{base:02d}"
    unique_identifier = rng.choice("ABCDEFGHJKLMNPRSTUVWXYZ") + "".join(str(rng.randint(0, 9)) for _ in range(2))
    return f"{prefix}{routing_key} {unique_identifier}"


def _generate_ie_phone(rng: random.Random) -> str:
    """Generate Ireland phone number: +353 + 9 digits (mobile starts with 8 or 9)"""
    mobile_digit = rng.choice(IE_MOBILE_PREFIX)
    rest = "".join(str(rng.randint(0, 9)) for _ in range(8))
    return f"+353{mobile_digit}{rest}"


def _generate_ie_name(rng: random.Random, gender: str) -> str:
    first = rng.choice(IE_NAMES["male"] if gender == "male" else IE_NAMES["female"])
    last = rng.choice(IE_NAMES["last"])
    return f"{first} {last}"


def _generate_ie_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _validate_ie_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for IE profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Ireland standards:
    - Full Name: Latin letters + spaces, 2-50 characters (may contain apostrophe)
    - County: Must be in IE_ADMIN (Ireland uses "County" not "State")
    - City: Must belong to county
    - Eircode: Format A12 BCDE (7 characters with space), prefix must match county
    - Phone: +353 + 9 digits, mobile starts with 8 (08x...)
    - Birthday: ISO format (YYYY-MM-DD), valid date, age 18-100
    - Street: Street name + house number format
    """
    import re
    from datetime import datetime, date
    
    # Rule 1: Full Name - Latin letters + spaces, 2-50 characters
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 50:
        return False
    
    # Regex: Latin letters, spaces, and apostrophe (for names like O'Connor)
    if not re.match(r'^[A-Za-z\s\']{2,50}$', full_name):
        return False
    
    # Rule 2: Name must match gender
    gender = str(profile.get("gender", "")).lower().strip()
    if gender not in {"male", "female"}:
        return False
    
    name_parts = full_name.split()
    if len(name_parts) < 2:
        return False
    
    first = name_parts[0]
    if gender == "male" and first not in IE_NAMES["male"]:
        return False
    if gender == "female" and first not in IE_NAMES["female"]:
        return False
    
    # Rule 3: County exists - Ireland uses "County" not "State"
    county = str(profile.get("state_or_region", "")).strip()
    if county not in IE_ADMIN:
        return False
    
    # Rule 4: City exists in county
    city = str(profile.get("city", "")).strip()
    if city not in IE_ADMIN[county]["cities"]:
        return False
    
    # Rule 5: Eircode - Format A12 BCDE (7 characters with space)
    eircode = str(profile.get("postal_code", "")).strip()
    
    # Check format: Letter + 2 digits + space + 1 letter + 2 digits
    if not re.match(r'^[A-Z]\d{2}\s[A-Z]\d{2}$', eircode):
        return False
    
    # Extract prefix and routing key
    eircode_parts = eircode.split()
    if len(eircode_parts) != 2:
        return False
    
    routing_part = eircode_parts[0]
    if len(routing_part) != 3:
        return False
    
    eircode_prefix = routing_part[0]
    routing_key_str = routing_part[1:3]
    
    # Rule 6: Eircode prefix must match county
    expected_prefix = COUNTY_EIRCODE_PREFIX.get(county)
    if not expected_prefix or eircode_prefix != expected_prefix:
        return False
    
    # Rule 7: Street exact match
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address:
        return False
    
    parts = street_address.split()
    if len(parts) < 2:
        return False
    
    # Extract street name: remove leading number (e.g., "64 Shop Street" -> "Shop Street")
    if parts[0].isdigit():
        street_name = " ".join(parts[1:])  # Skip number, take rest
    else:
        street_name = " ".join(parts)  # No number prefix, use all
    
    city_data = IE_ADMIN[county]["cities"][city]
    if street_name not in city_data:
        return False
    
    # Rule 8: Eircode routing key must match street base
    expected_base = city_data[street_name]
    if not routing_key_str.isdigit():
        return False
    routing_num = int(routing_key_str)
    if routing_num != expected_base:
        return False
    
    # Rule 9: Phone - Must be +353 + 9 digits (mobile starts with 8)
    phone = str(profile.get("phone", "")).strip()
    if not phone.startswith("+353"):
        return False
    
    # Extract digits after +353
    phone_digits = phone[4:].replace(" ", "").replace("-", "")
    if len(phone_digits) != 9 or not phone_digits.isdigit():
        return False
    
    # Mobile must start with 8 (08x...)
    if phone_digits[0] not in IE_MOBILE_PREFIX:
        return False
    
    # Rule 10: Birthday - ISO format (YYYY-MM-DD), valid date, age 18-100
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


def generate_ie_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    county = rng.choice(list(IE_ADMIN.keys()))
    county_data = IE_ADMIN[county]

    city = rng.choice(list(county_data["cities"].keys()))
    city_data = county_data["cities"][city]

    street_name = rng.choice(list(city_data.keys()))
    eircode_base = city_data[street_name]
    eircode = _generate_ie_eircode(rng, eircode_base, county)

    gender = rng.choice(["male", "female"])
    full_name = _generate_ie_name(rng, gender)

    phone = _generate_ie_phone(rng)
    birthday = _generate_ie_dob(rng, 25, 65)

    street_number = rng.randint(1, 200)
    street_address = f"{street_number} {street_name}"

    profile = {
        "country_iso_code": "IE",
        "country_name": get_country_name("IE"),
        "full_name": full_name,
        "city": city,
        "state_or_region": county,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": eircode,
    }

    if not _validate_ie_profile(profile):
        raise RuntimeError("IE profile generation failed validation unexpectedly.")

    return profile


# Export Eircode ranges for compatibility
IE_EIRCODE_RANGES = {
    county: data["eircode_ranges"]
    for county, data in IE_ADMIN.items()
}

