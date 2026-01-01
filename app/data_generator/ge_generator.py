"""
Georgia (GE) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing regions/cities/streets)
- City/Street -> postal code (format-only validation, no hard cross-field check)
- Deterministic via seed (same seed => same output)
"""
import re
import random
from typing import Dict, Any, List, Tuple, Optional
from datetime import date, timedelta

from .base import get_country_name

# Determinism anchor for seeded runs
GE_DETERMINISM_ANCHOR_TODAY = date(2026, 1, 1)

# Georgia administrative hierarchy (Region -> City -> Streets with postal codes)
# Georgia postal codes: 4 digits
GE_ADMIN: Dict[str, Dict[str, Any]] = {
    "Tbilisi": {
        "postcode_ranges": [(100, 1999)],
        "cities": {
            "Tbilisi": {
                "Rustaveli Avenue": "0100",
                "Agmashenebeli Avenue": "0100",
                "Chavchavadze Avenue": "0179",
                "Aghmashenebeli Avenue": "0100",
                "Kote Abkhazi Street": "0100",
            },
        },
    },
    "Adjara": {
        "postcode_ranges": [(6000, 6999)],
        "cities": {
            "Batumi": {
                "Rustaveli Avenue": "6000",
                "Ninoshvili Street": "6000",
                "Gorgiladze Street": "6000",
            },
        },
    },
    "Imereti": {
        "postcode_ranges": [(4600, 4999)],
        "cities": {
            "Kutaisi": {
                "Tamar Mepe Avenue": "4600",
                "Agmashenebeli Street": "4600",
                "Chavchavadze Street": "4600",
            },
        },
    },
    "Kakheti": {
        "postcode_ranges": [(2200, 2299)],
        "cities": {
            "Telavi": {
                "Rustaveli Avenue": "2200",
                "Agmashenebeli Street": "2200",
            },
        },
    },
    "Samegrelo-Zemo Svaneti": {
        "postcode_ranges": [(3200, 3299)],
        "cities": {
            "Zugdidi": {
                "Rustaveli Avenue": "3200",
                "Agmashenebeli Street": "3200",
            },
        },
    },
    "Kvemo Kartli": {
        "postcode_ranges": [(2400, 2499)],
        "cities": {
            "Rustavi": {
                "Rustaveli Avenue": "2400",
                "Agmashenebeli Street": "2400",
            },
        },
    },
}

# Georgian names dataset (transliterated for compatibility)
GE_NAMES = {
    "male": [
        "Giorgi", "Davit", "Luka", "Nikoloz", "Sandro", "Nika", "Levan", "Giga",
        "Tornike", "Mikheil", "Giorgi", "Beka", "Vakhtang", "Zurab", "Temur",
        "Giorgi", "Irakli", "Shota", "Vano", "Gela"
    ],
    "female": [
        "Nino", "Mariam", "Ana", "Tamuna", "Ketevan", "Nana", "Salome", "Lika",
        "Natia", "Maia", "Eka", "Tamar", "Nutsa", "Sopio", "Elene", "Lali",
        "Rusudan", "Tinatin", "Nino", "Mariam"
    ],
    "last": [
        "Gelashvili", "Mamadashvili", "Beridze", "Kapanadze", "Gogoladze", "Kvirkvelia",
        "Japaridze", "Kakabadze", "Chkheidze", "Gogiberidze", "Kvashilava", "Gogolashvili",
        "Mchedlishvili", "Kvaratskhelia", "Gogitidze", "Kapanadze", "Beridze", "Gelashvili",
        "Mamadashvili", "Kvirkvelia"
    ],
}

# Georgia mobile phone prefixes (after +995)
# Common mobile operators: 5XX, 7XX (followed by 6 digits)
# Format: +995 + 3-digit prefix (5XX/7XX) + 6 digits = 9 digits after +995
# Mobile prefixes: 551, 555, 557, 558, 559, 568, 570, 571, 574, 577, 579, 790, 791, 792, 793, 794, 795, 796, 797, 798, 799
GE_MOBILE_PREFIXES: List[str] = ["551", "555", "557", "558", "559", "568", "570", "571", "574", "577", "579", "790", "791", "792", "793", "794", "795", "796", "797", "798", "799"]


def _normalize_ge_phone(phone: str) -> str:
    """Normalize Georgia phone number to +995 format."""
    p = phone.strip().replace(" ", "").replace("-", "")
    # 00995... -> +995...
    if p.startswith("00995"):
        p = "+995" + p[5:]
    # 995... -> +995... (but not if already +995...)
    elif p.startswith("995") and not p.startswith("+995"):
        p = "+995" + p[3:]
    # local 0XXXXXXXXX -> +995XXXXXXXXX (drop the leading 0)
    elif p.startswith("0") and len(p) >= 9 and p.isdigit():
        p = "+995" + p[1:]
    return p


def _generate_ge_phone(rng: random.Random) -> str:
    """Generate Georgia phone number: +995 + 3-digit prefix (5XX/7XX) + 6 digits (9 digits after +995)"""
    # Format: +995 + 3-digit prefix (5XX/7XX) + 6 digits = 9 digits total after +995
    # Example: +995551234567
    prefix = rng.choice(GE_MOBILE_PREFIXES)
    rest = "".join(str(rng.randint(0, 9)) for _ in range(6))
    return f"+995{prefix}{rest}"


def _generate_ge_name(rng: random.Random, gender: str) -> str:
    if gender.lower() == "male":
        first_name = rng.choice(GE_NAMES["male"])
    else:
        first_name = rng.choice(GE_NAMES["female"])
    last_name = rng.choice(GE_NAMES["last"])
    return f"{first_name} {last_name}"


def _safe_year_shift(d: date, years: int) -> date:
    """Safely shift a date by years, handling Feb 29 edge cases."""
    y = d.year + years
    try:
        return d.replace(year=y)
    except ValueError:
        # Handle Feb 29 -> Feb 28 for non-leap years
        return d.replace(year=y, day=28)


def _generate_ge_dob(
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


def _validate_ge_profile(profile: Dict[str, Any], today: Optional[date] = None) -> bool:
    """
    Auto-reject rules for GE profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Georgia standards:
    - Full Name: Latin letters + spaces, 2-50 characters
    - Region: Must be in GE_ADMIN (Georgia uses "Region" not "State")
    - City: Must belong to region
    - Postal Code: 4 digits, format-only validation
    - Phone: +995 + 3-digit prefix (5XX/7XX) + 6 digits (9 digits after +995)
    - Birthday: ISO format (YYYY-MM-DD), valid date, age [25, 65] (strict bounds)
    - Street: Street name + house number format
    """
    import re
    from datetime import datetime
    
    if today is None:
        today = date.today()
    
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
    
    first_name = name_parts[0]
    if gender == "male":
        if first_name not in GE_NAMES["male"]:
            return False
    elif gender == "female":
        if first_name not in GE_NAMES["female"]:
            return False
    
    # Rule 3: Region exists - Georgia uses "Region" not "State"
    region = str(profile.get("state_or_region", "")).strip()
    if region not in GE_ADMIN:
        return False
    
    region_data = GE_ADMIN[region]
    
    # Rule 4: City exists in region
    city = str(profile.get("city", "")).strip()
    if city not in region_data["cities"]:
        return False
    
    city_data = region_data["cities"][city]
    
    # Rule 5: Postal Code - Must be 4 digits
    postcode = str(profile.get("postal_code", "")).strip()
    if len(postcode) != 4 or not postcode.isdigit():
        return False
    
    # Rule 6: Street validation - extract street name from address
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address:
        return False
    
    # Extract street name (remove house number)
    street_parts = street_address.split()
    if len(street_parts) < 2:
        return False
    
    # Last part should be house number
    if not street_parts[-1].isdigit():
        return False
    
    street_name = " ".join(street_parts[:-1])
    
    # Check if street exists in city
    if street_name not in city_data:
        return False
    
    # Rule 7: Phone - Must be +995 + 3-digit prefix (5XX/7XX) + 6 digits (9 digits after +995)
    phone_raw = str(profile.get("phone", ""))
    phone = _normalize_ge_phone(phone_raw)
    
    # Must match +995 + 3-digit prefix + 6 digits = 9 digits after +995
    if not re.fullmatch(r"\+995\d{9}", phone):
        return False
    
    # Check prefix is valid mobile operator (5XX or 7XX)
    prefix = phone[4:7]  # After +995
    if prefix not in GE_MOBILE_PREFIXES:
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
    
    return True


def generate_ge_profile(seed: Optional[int] = None, today: Optional[date] = None) -> Dict[str, Any]:
    """
    Generate a complete Georgia profile following strict administrative hierarchy.
    Flow: Region → City → Street → Phone → Name → DOB
    
    Deterministic generator:
    - Same seed => same output 100% (time-stable via anchor)
    - No seed => random but still always passes validation
    
    Args:
        seed: Random seed for deterministic generation
        today: Reference date for DOB calculation (default: anchor date if seeded, else date.today())
    """
    rng = random.Random(seed)
    
    if today is None:
        today = GE_DETERMINISM_ANCHOR_TODAY if seed is not None else date.today()
    
    max_attempts = 50
    for attempt in range(max_attempts):
        region = rng.choice(list(GE_ADMIN.keys()))
        region_data = GE_ADMIN[region]

        city = rng.choice(list(region_data["cities"].keys()))
        city_data = region_data["cities"][city]

        street_name = rng.choice(list(city_data.keys()))
        postal_code = city_data[street_name]

        gender = rng.choice(["male", "female"])
        full_name = _generate_ge_name(rng, gender)

        phone = _generate_ge_phone(rng)
        birthday = _generate_ge_dob(rng, today, 25, 65)

        house_number = rng.randint(1, 200)
        street_address = f"{street_name} {house_number}"

        profile = {
            "country_iso_code": "GE",
            "country_name": get_country_name("GE"),
            "full_name": full_name,
            "city": city,
            "state_or_region": region,
            "gender": gender,
            "birthday": birthday,
            "phone": phone,
            "street_address": street_address,
            "postal_code": postal_code,
        }

        if _validate_ge_profile(profile, today=today):
            return profile

    # Fallback with known good combination
    region = rng.choice(list(GE_ADMIN.keys()))
    region_data = GE_ADMIN[region]
    city = rng.choice(list(region_data["cities"].keys()))
    city_data = region_data["cities"][city]
    street_name = rng.choice(list(city_data.keys()))
    postal_code = city_data[street_name]
    gender = rng.choice(["male", "female"])
    full_name = _generate_ge_name(rng, gender)
    phone = _generate_ge_phone(rng)
    birthday = _generate_ge_dob(rng, today, 25, 65)
    house_number = rng.randint(1, 200)
    street_address = f"{street_name} {house_number}"
    
    profile = {
        "country_iso_code": "GE",
        "country_name": get_country_name("GE"),
        "full_name": full_name,
        "city": city,
        "state_or_region": region,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }
    
    if not _validate_ge_profile(profile, today=today):
        raise RuntimeError("GE fallback profile failed validation unexpectedly.")
    return profile


# Export postcode ranges for compatibility (region-level)
# Computed dynamically from actual street postcodes to ensure consistency
GE_POSTCODE_RANGES = {
    region: [
        (
            min(int(pc) for city_map in data["cities"].values() for pc in city_map.values()),
            max(int(pc) for city_map in data["cities"].values() for pc in city_map.values()),
        )
    ]
    for region, data in GE_ADMIN.items()
}

