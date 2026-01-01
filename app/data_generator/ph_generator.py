"""
Philippines (PH) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing regions/cities/streets)
- City/Street -> exact ZIP code (no +/- variation)
- Exact street match (no substring)
- Deterministic via seed (same seed => same output)
"""
import random
from typing import Dict, Any, Optional
from datetime import date, timedelta

from .base import get_country_name


# Philippines administrative hierarchy (Region -> City -> Streets with specific ZIP codes)
# Philippines ZIP codes: 4 digits
PH_ADMIN: Dict[str, Dict[str, Any]] = {
    "Metro Manila": {
        "zip_ranges": [(1000, 1999)],
        "cities": {
            "Manila": {
                "Rizal Avenue": 1000,
                "Taft Avenue": 1004,
                "Roxas Boulevard": 1000,
                "Quezon Boulevard": 1008,
                "Escolta Street": 1006,
            },
            "Makati": {
                "Ayala Avenue": 1226,
                "Buendia Avenue": 1235,
                "Paseo de Roxas": 1226,
            },
            "Quezon City": {
                "EDSA": 1100,
                "Quezon Avenue": 1101,
                "Commonwealth Avenue": 1121,
            },
        },
    },
    "Calabarzon": {
        "zip_ranges": [(4000, 4999)],
        "cities": {
            "Calamba": {
                "National Highway": 4027,
                "Poblacion": 4027,
            },
            "Batangas City": {
                "Rizal Avenue": 4200,
                "P. Burgos Street": 4200,
            },
        },
    },
    "Central Luzon": {
        "zip_ranges": [(2000, 2999)],
        "cities": {
            "Angeles": {
                "MacArthur Highway": 2009,
                "Nepo Mart": 2009,
            },
            "Olongapo": {
                "Rizal Avenue": 2200,
                "Magsaysay Drive": 2200,
            },
        },
    },
    "Western Visayas": {
        "zip_ranges": [(5000, 5999), (6000, 6999)],
        "cities": {
            "Iloilo City": {
                "J.M. Basa Street": 5000,
                "General Luna Street": 5000,
            },
            "Bacolod": {
                "Lacson Street": 6100,
                "Araneta Street": 6100,
            },
        },
    },
}

# Philippine names dataset
PH_NAMES = {
    "male": [
        "Juan", "Jose", "Carlos", "Miguel", "Antonio", "Francisco", "Manuel",
        "Ricardo", "Roberto", "Fernando", "Eduardo", "Ramon", "Alberto", "Mario",
        "Rodrigo", "Rafael", "Daniel", "Mark", "John", "Michael",
    ],
    "female": [
        "Maria", "Ana", "Carmen", "Rosa", "Teresa", "Cristina", "Patricia",
        "Angela", "Elena", "Isabel", "Lucia", "Sofia", "Andrea", "Michelle",
        "Jennifer", "Grace", "Karen", "Sarah", "Lisa", "Diana",
    ],
    "last": [
        "Santos", "Reyes", "Cruz", "Bautista", "Ocampo", "Garcia", "Rodriguez",
        "Lopez", "Martinez", "Torres", "Del Rosario", "Ramos", "Villanueva",
        "Fernandez", "Gonzalez", "Rivera", "Diaz", "Mendoza", "Castillo", "Aquino",
    ],
}

# Philippines mobile phone prefixes (after +63): typically 9 digits starting with 9
PH_MOBILE_PREFIX = "9"


def _generate_ph_phone(rng: random.Random) -> str:
    """Generate Philippines phone number: +639 + 9 digits (mobile format)"""
    # Format: +639 + 9 digits = 13 characters total
    # Mobile starts with 9, followed by 9 more digits
    mobile_digit = PH_MOBILE_PREFIX
    rest = "".join(str(rng.randint(0, 9)) for _ in range(9))  # Fixed: 9 digits, not 8
    return f"+63{mobile_digit}{rest}"


def _generate_ph_name(rng: random.Random, gender: str) -> str:
    first = rng.choice(PH_NAMES["male"] if gender == "male" else PH_NAMES["female"])
    last = rng.choice(PH_NAMES["last"])
    return f"{first} {last}"


def _safe_year_shift(d: date, years: int) -> date:
    """Safely shift a date by N years, handling Feb 29 edge cases."""
    y = d.year + years
    try:
        return d.replace(year=y)
    except ValueError:
        return d.replace(year=y, day=28)  # Feb 29 -> Feb 28


def _generate_ph_dob(rng: random.Random, min_age: int = 25, max_age: int = 65, today: Optional[date] = None) -> str:
    """Generate DOB ensuring age is strictly in [min_age, max_age] range."""
    today = today or date.today()
    earliest = _safe_year_shift(today, -(max_age + 1)) + timedelta(days=1)
    latest = _safe_year_shift(today, -min_age)
    span = (latest - earliest).days
    dob = earliest + timedelta(days=rng.randint(0, span))  # inclusive
    return dob.strftime("%Y-%m-%d")


def _validate_ph_profile(profile: Dict[str, Any], today: Optional[date] = None) -> bool:
    """
    Auto-reject rules for PH profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Philippines standards:
    - Full Name: Latin letters + spaces, 2-50 characters
    - Region: Must be in PH_ADMIN (Philippines uses "Region" not "State")
    - City: Must belong to region
    - Postal Code: 4 digits, must match street and region
    - Phone: +639 + 9 digits (mobile) = 13 characters total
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
    if gender == "male" and first not in PH_NAMES["male"]:
        return False
    if gender == "female" and first not in PH_NAMES["female"]:
        return False
    
    # Rule 3: Region exists - Philippines uses "Region" not "State"
    region = str(profile.get("state_or_region", "")).strip()
    if region not in PH_ADMIN:
        return False
    
    # Rule 4: City exists in region
    city = str(profile.get("city", "")).strip()
    if city not in PH_ADMIN[region]["cities"]:
        return False
    
    # Rule 5: ZIP Code - Must be 4 digits
    zip_code = str(profile.get("postal_code", "")).strip()
    if len(zip_code) != 4 or not zip_code.isdigit():
        return False
    zip_int = int(zip_code)
    
    # Validate ZIP code is in region zip_ranges
    region_data = PH_ADMIN[region]
    zip_matches = False
    for lo, hi in region_data["zip_ranges"]:
        if lo <= zip_int <= hi:
            zip_matches = True
            break
    
    if not zip_matches:
        return False
    
    # Rule 6: Street exact match
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address:
        return False
    
    parts = street_address.split()
    if len(parts) < 2:
        return False
    
    # Extract street name: remove leading number (e.g., "7535 MacArthur Highway" -> "MacArthur Highway")
    if parts[0].isdigit():
        street_name = " ".join(parts[1:])  # Skip number, take rest
    else:
        street_name = " ".join(parts)  # No number prefix, use all
    
    city_data = PH_ADMIN[region]["cities"][city]
    if street_name not in city_data:
        return False
    
    # Rule 7: ZIP must match street
    expected_zip = city_data[street_name]
    if zip_int != expected_zip:
        return False
    
    # Rule 8: Phone - Must be +639 + 9 digits (mobile format)
    phone = str(profile.get("phone", "")).strip()
    if not phone.startswith("+63"):
        return False
    
    # Extract digits after +63
    phone_digits = phone[3:].replace(" ", "").replace("-", "")
    
    # Format: +639 + 9 digits = 10 digits total after +63
    # Mobile must start with 9, followed by 9 more digits
    if len(phone_digits) != 10 or not phone_digits.isdigit():
        return False
    
    # First digit must be 9 (mobile prefix)
    if phone_digits[0] != PH_MOBILE_PREFIX:
        return False
    
    # Rule 9: Birthday - ISO format (YYYY-MM-DD), valid date, age 18-100
    birthday = str(profile.get("birthday", ""))
    try:
        # Check format: YYYY-MM-DD
        if not re.match(r'^\d{4}-\d{2}-\d{2}$', birthday):
            return False
        
        birth_date = datetime.strptime(birthday, "%Y-%m-%d").date()
        today = today or date.today()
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


def generate_ph_profile(seed: Optional[int] = None, today: Optional[date] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    - Pass today for deterministic date-dependent fields (DOB, age validation)
    """
    rng = random.Random(seed)

    region = rng.choice(list(PH_ADMIN.keys()))
    region_data = PH_ADMIN[region]

    city = rng.choice(list(region_data["cities"].keys()))
    city_data = region_data["cities"][city]

    street_name = rng.choice(list(city_data.keys()))
    zip_code = f"{city_data[street_name]:04d}"

    gender = rng.choice(["male", "female"])
    full_name = _generate_ph_name(rng, gender)

    phone = _generate_ph_phone(rng)
    birthday = _generate_ph_dob(rng, 25, 65, today=today)

    street_number = rng.randint(1, 9999)
    street_address = f"{street_number} {street_name}"

    profile = {
        "country_iso_code": "PH",
        "country_name": get_country_name("PH"),
        "full_name": full_name,
        "city": city,
        "state_or_region": region,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": zip_code,
    }

    if not _validate_ph_profile(profile, today=today):
        raise RuntimeError("PH profile generation failed validation unexpectedly.")

    return profile


# Export ZIP ranges for compatibility
PH_ZIP_RANGES = {
    region: data["zip_ranges"]
    for region, data in PH_ADMIN.items()
}

