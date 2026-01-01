"""
Algeria (DZ) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing wilayas/cities/streets)
- City/Street -> postal code (format-only validation, no hard cross-field check)
- Deterministic via seed (same seed => same output)
"""
import re
import random
from typing import Dict, Any, List, Tuple, Optional
from datetime import date, timedelta

from .base import get_country_name

# Determinism anchor for seeded runs
DZ_DETERMINISM_ANCHOR_TODAY = date(2026, 1, 1)

# Algeria administrative hierarchy (Wilaya -> City -> Streets with postal codes)
# Algeria postal codes: 5 digits
DZ_ADMIN: Dict[str, Dict[str, Any]] = {
    "Algiers": {
        "postcode_ranges": [(10000, 16999)],
        "cities": {
            "Algiers": {
                "Rue Didouche Mourad": "16000",
                "Boulevard Che Guevara": "16000",
                "Rue Larbi Ben M'hidi": "16000",
                "Avenue Pasteur": "16000",
                "Boulevard Zirout Youcef": "16000",
            },
            "Bab Ezzouar": {
                "Rue de la République": "16320",
                "Boulevard Colonel Amirouche": "16320",
            },
        },
    },
    "Oran": {
        "postcode_ranges": [(31000, 31999)],
        "cities": {
            "Oran": {
                "Boulevard de la Soummam": "31000",
                "Rue Larbi Ben M'hidi": "31000",
                "Boulevard de la Victoire": "31000",
                "Rue Ahmed Zabana": "31000",
            },
        },
    },
    "Constantine": {
        "postcode_ranges": [(25000, 25999)],
        "cities": {
            "Constantine": {
                "Boulevard de la République": "25000",
                "Rue Larbi Ben M'hidi": "25000",
                "Avenue Ali Mendjeli": "25000",
            },
        },
    },
    "Annaba": {
        "postcode_ranges": [(23000, 23999)],
        "cities": {
            "Annaba": {
                "Boulevard de la Révolution": "23000",
                "Rue Didouche Mourad": "23000",
                "Avenue du 1er Novembre": "23000",
            },
        },
    },
    "Blida": {
        "postcode_ranges": [(9000, 9999)],
        "cities": {
            "Blida": {
                "Rue de la République": "09000",
                "Boulevard Colonel Amirouche": "09000",
            },
        },
    },
    "Setif": {
        "postcode_ranges": [(19000, 19999)],
        "cities": {
            "Setif": {
                "Boulevard de l'Indépendance": "19000",
                "Rue Larbi Ben M'hidi": "19000",
            },
        },
    },
    "Tizi Ouzou": {
        "postcode_ranges": [(15000, 15999)],
        "cities": {
            "Tizi Ouzou": {
                "Boulevard Colonel Amirouche": "15000",
                "Rue de la République": "15000",
            },
        },
    },
}

# Algerian names dataset (transliterated for compatibility)
DZ_NAMES = {
    "male": [
        "Mohamed", "Ahmed", "Ali", "Hassan", "Hussein", "Omar", "Youssef", "Karim",
        "Bilal", "Amine", "Said", "Nabil", "Rachid", "Salah", "Tarek", "Fares",
        "Mehdi", "Samir", "Zakaria", "Malik"
    ],
    "female": [
        "Fatima", "Aicha", "Khadija", "Zineb", "Sara", "Nour", "Lina", "Yasmine",
        "Salma", "Amira", "Nadia", "Samira", "Leila", "Soraya", "Djamila", "Nabila",
        "Rania", "Hiba", "Ines", "Malika"
    ],
    "last": [
        "Benali", "Bensaid", "Bouazza", "Boumediene", "Boukhalfa", "Bouaziz", "Bouhafs",
        "Boukhari", "Boukhobza", "Boukhris", "Boumediene", "Bourahla", "Bouras",
        "Bourouba", "Bouslama", "Boutaleb", "Boutouil", "Bouzid", "Brahimi", "Chaoui"
    ],
}

# Algeria mobile phone prefixes (after +213)
# Common mobile operators: 5, 6, 7 (followed by 8 digits)
# Format: +213 + 1 digit (5/6/7) + 8 digits = 9 digits after +213
DZ_MOBILE_PREFIXES: List[str] = ["5", "6", "7"]


def _pick_dz_postcode_from_ranges(rng: random.Random, ranges: List[Tuple[int, int]]) -> str:
    lo, hi = rng.choice(ranges)
    return f"{rng.randint(lo, hi):05d}"


def _normalize_dz_phone(phone: str) -> str:
    """Normalize Algeria phone number to +213 format."""
    p = phone.strip().replace(" ", "").replace("-", "")
    # 00213... -> +213...
    if p.startswith("00213"):
        p = "+213" + p[5:]
    # 213... -> +213... (but not if already +213...)
    elif p.startswith("213") and not p.startswith("+213"):
        p = "+213" + p[3:]
    # local 0XXXXXXXXX -> +213XXXXXXXXX (drop the leading 0)
    elif p.startswith("0") and len(p) == 10 and p.isdigit():
        p = "+213" + p[1:]
    return p


def _generate_dz_phone(rng: random.Random) -> str:
    """Generate Algeria phone number: +213 + 1-digit prefix (5/6/7) + 8 digits (9 digits after +213)"""
    # Format: +213 + 1-digit prefix (5/6/7) + 8 digits = 9 digits total after +213
    # Example: +213512345678
    prefix = rng.choice(DZ_MOBILE_PREFIXES)
    rest = "".join(str(rng.randint(0, 9)) for _ in range(8))
    return f"+213{prefix}{rest}"


def _generate_dz_name(rng: random.Random, gender: str) -> str:
    if gender.lower() == "male":
        first_name = rng.choice(DZ_NAMES["male"])
    else:
        first_name = rng.choice(DZ_NAMES["female"])
    last_name = rng.choice(DZ_NAMES["last"])
    return f"{first_name} {last_name}"


def _safe_year_shift(d: date, years: int) -> date:
    """Safely shift a date by years, handling Feb 29 edge cases."""
    y = d.year + years
    try:
        return d.replace(year=y)
    except ValueError:
        # Handle Feb 29 -> Feb 28 for non-leap years
        return d.replace(year=y, day=28)


def _generate_dz_dob(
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


def _validate_dz_profile(profile: Dict[str, Any], today: Optional[date] = None) -> bool:
    """
    Auto-reject rules for DZ profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Algeria standards:
    - Full Name: Latin letters + spaces, 2-50 characters
    - Wilaya: Must be in DZ_ADMIN (Algeria uses "Wilaya" not "State")
    - City: Must belong to wilaya
    - Postal Code: 5 digits, format-only validation
    - Phone: +213 + 1-digit prefix (5/6/7) + 8 digits (9 digits after +213)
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
        if first_name not in DZ_NAMES["male"]:
            return False
    elif gender == "female":
        if first_name not in DZ_NAMES["female"]:
            return False
    
    # Rule 3: Wilaya exists - Algeria uses "Wilaya" not "State"
    wilaya = str(profile.get("state_or_region", "")).strip()
    if wilaya not in DZ_ADMIN:
        return False
    
    wilaya_data = DZ_ADMIN[wilaya]
    
    # Rule 4: City exists in wilaya
    city = str(profile.get("city", "")).strip()
    if city not in wilaya_data["cities"]:
        return False
    
    city_data = wilaya_data["cities"][city]
    
    # Rule 5: Postal Code - Must be 5 digits
    postcode = str(profile.get("postal_code", "")).strip()
    if len(postcode) != 5 or not postcode.isdigit():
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
    
    # Rule 7: Phone - Must be +213 + 1-digit prefix (5/6/7) + 8 digits (9 digits after +213)
    phone_raw = str(profile.get("phone", ""))
    phone = _normalize_dz_phone(phone_raw)
    
    # Must match +213 + 1-digit prefix + 8 digits = 9 digits after +213
    if not re.fullmatch(r"\+213[567]\d{8}", phone):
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


def generate_dz_profile(seed: Optional[int] = None, today: Optional[date] = None) -> Dict[str, Any]:
    """
    Generate a complete Algeria profile following strict administrative hierarchy.
    Flow: Wilaya → City → Street → Phone → Name → DOB
    
    Deterministic generator:
    - Same seed => same output 100% (time-stable via anchor)
    - No seed => random but still always passes validation
    
    Args:
        seed: Random seed for deterministic generation
        today: Reference date for DOB calculation (default: anchor date if seeded, else date.today())
    """
    rng = random.Random(seed)
    
    if today is None:
        today = DZ_DETERMINISM_ANCHOR_TODAY if seed is not None else date.today()
    
    max_attempts = 50
    for attempt in range(max_attempts):
        wilaya = rng.choice(list(DZ_ADMIN.keys()))
        wilaya_data = DZ_ADMIN[wilaya]

        city = rng.choice(list(wilaya_data["cities"].keys()))
        city_data = wilaya_data["cities"][city]

        street_name = rng.choice(list(city_data.keys()))
        postal_code = city_data[street_name]

        gender = rng.choice(["male", "female"])
        full_name = _generate_dz_name(rng, gender)

        phone = _generate_dz_phone(rng)
        birthday = _generate_dz_dob(rng, today, 25, 65)

        house_number = rng.randint(1, 200)
        street_address = f"{street_name} {house_number}"

        profile = {
            "country_iso_code": "DZ",
            "country_name": get_country_name("DZ"),
            "full_name": full_name,
            "city": city,
            "state_or_region": wilaya,
            "gender": gender,
            "birthday": birthday,
            "phone": phone,
            "street_address": street_address,
            "postal_code": postal_code,
        }

        if _validate_dz_profile(profile, today=today):
            return profile

    # Fallback with known good combination
    wilaya = rng.choice(list(DZ_ADMIN.keys()))
    wilaya_data = DZ_ADMIN[wilaya]
    city = rng.choice(list(wilaya_data["cities"].keys()))
    city_data = wilaya_data["cities"][city]
    street_name = rng.choice(list(city_data.keys()))
    postal_code = city_data[street_name]
    gender = rng.choice(["male", "female"])
    full_name = _generate_dz_name(rng, gender)
    phone = _generate_dz_phone(rng)
    birthday = _generate_dz_dob(rng, today, 25, 65)
    house_number = rng.randint(1, 200)
    street_address = f"{street_name} {house_number}"
    
    profile = {
        "country_iso_code": "DZ",
        "country_name": get_country_name("DZ"),
        "full_name": full_name,
        "city": city,
        "state_or_region": wilaya,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }
    
    if not _validate_dz_profile(profile, today=today):
        raise RuntimeError("DZ fallback profile failed validation unexpectedly.")
    return profile


# Export postcode ranges for compatibility (wilaya-level)
# Computed dynamically from actual street postcodes to ensure consistency
DZ_POSTCODE_RANGES = {
    wilaya: [
        (
            min(int(pc) for city_map in data["cities"].values() for pc in city_map.values()),
            max(int(pc) for city_map in data["cities"].values() for pc in city_map.values()),
        )
    ]
    for wilaya, data in DZ_ADMIN.items()
}

