"""
Chile (CL) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing regions/cities/streets)
- City/Street -> exact postal code (no +/- variation)
- Exact street match (no substring)
- Deterministic via seed (same seed => same output)
"""
from typing import Dict, Any, Optional
import random
import unicodedata
import re
from datetime import date

from .base import get_country_name


# Smart quotes/apostrophes to normalize to ASCII
_SMART_APOSTROPHES = {
    "\u2019": "'",  # '
    "\u2018": "'",  # '
    "\u02BC": "'",  # ʼ
    "\uFF07": "'",  # ＇
}


def _norm_text(s: str) -> str:
    """
    Normalize text for consistent matching:
    - Unicode normalization (NFC composed form)
    - Smart quotes/apostrophes to ASCII
    - Whitespace normalization
    """
    s = s or ""
    # Normalize unicode (accents, composed forms)
    s = unicodedata.normalize("NFC", s)
    # Normalize apostrophes/quotes to ASCII
    for bad, good in _SMART_APOSTROPHES.items():
        s = s.replace(bad, good)
    # Collapse weird whitespace
    s = re.sub(r"\s+", " ", s).strip()
    return s

# Chile administrative hierarchy (Region -> City -> Streets with specific postal codes)
# Chile postal codes: 7 digits
CL_ADMIN: Dict[str, Dict[str, Any]] = {
    "Región Metropolitana": {
        "postcode_ranges": [(8320000, 8399999)],
        "cities": {
            "Santiago": {
                "Avenida Providencia": 8320000,
                "Avenida Las Condes": 8320000,
                "Avenida Libertador Bernardo O'Higgins": 8320000,
                "Avenida Santa María": 8320000,
                "Calle Moneda": 8320000,
            },
            "Las Condes": {
                "Avenida Apoquindo": 8320000,
                "Avenida Kennedy": 8320000,
            },
        },
    },
    "Región de Valparaíso": {
        "postcode_ranges": [(2340000, 2399999)],
        "cities": {
            "Valparaíso": {
                "Avenida Argentina": 2340000,
                "Avenida Pedro Montt": 2340000,
                "Calle Prat": 2340000,
            },
            "Viña del Mar": {
                "Avenida Libertad": 2520000,
                "Avenida San Martín": 2520000,
            },
        },
    },
    "Región del Biobío": {
        "postcode_ranges": [(4000000, 4099999)],
        "cities": {
            "Concepción": {
                "Avenida O'Higgins": 4030000,
                "Avenida Barros Arana": 4030000,
                "Calle Prat": 4030000,
            },
        },
    },
    "Región de La Araucanía": {
        "postcode_ranges": [(4780000, 4799999)],
        "cities": {
            "Temuco": {
                "Avenida Alemania": 4780000,
                "Avenida Caupolicán": 4780000,
            },
        },
    },
}

# Chilean names dataset
CL_NAMES = {
    "male": [
        "Juan", "Carlos", "Luis", "Miguel", "Pedro", "Francisco", "Diego",
        "Andrés", "Sebastián", "Felipe", "Rodrigo", "Cristóbal", "Matías",
        "Nicolás", "Javier", "Alejandro", "Daniel", "Gonzalo", "Ricardo",
    ],
    "female": [
        "María", "Carmen", "Ana", "Laura", "Patricia", "Sofía", "Valentina",
        "Isabella", "Fernanda", "Catalina", "Javiera", "Constanza", "Francisca",
        "Daniela", "Andrea", "Paula", "Carolina", "Camila", "Antonia",
    ],
    "last": [
        "González", "Muñoz", "Rojas", "Díaz", "Pérez", "Soto", "Contreras",
        "Silva", "Martínez", "Sepúlveda", "Morales", "Rodríguez", "López",
        "Fuentes", "Hernández", "Torres", "Araya", "Flores", "Espinoza",
    ],
}

# Chile phone format: +56 + 9 digits (mobile typically starts with 9)
CL_MOBILE_PREFIX = ["9"]

# Determinism anchor date for seeded runs
CL_DETERMINISM_ANCHOR_TODAY = date(2026, 1, 1)


def _codes_to_ranges(codes):
    """Convert sorted postcodes to minimal range tuples (no gaps)."""
    codes = sorted(set(int(c) for c in codes))
    if not codes:
        return [(0, 0)]
    ranges = []
    start = prev = codes[0]
    for c in codes[1:]:
        if c == prev + 1:
            prev = c
        else:
            ranges.append((start, prev))
            start = prev = c
    ranges.append((start, prev))
    return ranges


def _recompute_region_ranges(region_data: Dict[str, Any]) -> None:
    """Recompute postcode ranges from actual street postcodes in the region."""
    codes = []
    for city_data in region_data["cities"].values():
        codes.extend(city_data.values())
    region_data["postcode_ranges"] = _codes_to_ranges(codes)


# Recompute postcode ranges from actual data
for _r, _rd in CL_ADMIN.items():
    _recompute_region_ranges(_rd)

# Normalize name datasets for bulletproof matching
CL_NAMES_NORM = {
    k: {_norm_text(x) for x in v}
    for k, v in CL_NAMES.items()
}

# Normalize admin keys for bulletproof matching (handles NFD input, smart quotes, etc.)
CL_ADMIN_NORM: Dict[str, Dict[str, Any]] = {}
for r, rd in CL_ADMIN.items():
    r2 = _norm_text(r)
    CL_ADMIN_NORM[r2] = {"postcode_ranges": rd["postcode_ranges"], "cities": {}}
    for c, cd in rd["cities"].items():
        c2 = _norm_text(c)
        CL_ADMIN_NORM[r2]["cities"][c2] = {_norm_text(k): v for k, v in cd.items()}


def _generate_cl_name(rng: random.Random, gender: str) -> str:
    """Generate Chilean name from dataset."""
    given = rng.choice(CL_NAMES["male"] if gender.lower() == "male" else CL_NAMES["female"])
    last = rng.choice(CL_NAMES["last"])
    return f"{given} {last}"


def _generate_cl_phone(rng: random.Random, synthetic_mode: bool = True) -> str:
    """Generate Chile phone number: +56 + 9 digits (mobile starts with 9)."""
    if synthetic_mode:
        # Recognizable pattern for QA
        subscriber = "912345678"
    else:
        mobile_digit = rng.choice(CL_MOBILE_PREFIX)
        rest = "".join(str(rng.randint(0, 9)) for _ in range(8))
        subscriber = f"{mobile_digit}{rest}"
    
    return f"+56{subscriber}"


def _generate_cl_dob(rng: random.Random, today: date, min_age: int = 25, max_age: int = 65) -> str:
    """Generate date of birth in YYYY-MM-DD format."""
    birth_year = today.year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _postcode_in_region_range(region_data: Dict[str, Any], postcode: int) -> bool:
    """Check if postcode is within region's postcode ranges."""
    for lo, hi in region_data["postcode_ranges"]:
        if lo <= postcode <= hi:
            return True
    return False


def _validate_cl_profile(profile: Dict[str, Any], today: Optional[date] = None) -> bool:
    """
    Auto-reject rules for CL profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Chile standards:
    - Full Name: Latin letters + spaces, 2-50 characters
    - Region: Must be in CL_ADMIN (Chile uses "Region")
    - City: Must belong to region
    - Postal Code: 7 digits, must match exact street mapping AND within region postcode_ranges
    - Phone: +56 + 9 digits (mobile starts with 9)
    - Birthday: ISO format (YYYY-MM-DD), valid date, age 18-100
    - Street: Exact street name match (last comma-separated component)
    """
    import re
    from datetime import datetime, date as _date
    today = today or _date.today()
    
    # Rule 1: Full Name - Latin + Spanish diacritics + spaces + apostrophe/hyphen, 2-50 characters
    # Normalize to handle NFD input, smart quotes, whitespace
    full_name = _norm_text(str(profile.get("full_name", "")))
    if len(full_name) < 2 or len(full_name) > 50:
        return False
    
    # Regex: Latin + Spanish diacritics (À-ÖØ-öø-ÿ includes á, é, í, ó, ú, ñ, ü, etc.) + spaces + apostrophe/hyphen
    if not re.match(r"^[A-Za-zÀ-ÖØ-öø-ÿ\s'-]{2,50}$", full_name):
        return False
    
    # Rule 2: Name must match gender
    gender = str(profile.get("gender", "")).lower().strip()
    if gender not in {"male", "female"}:
        return False
    
    # Check name parts
    parts = full_name.split()
    if len(parts) < 2:
        return False
    
    last = parts[-1]
    given = " ".join(parts[:-1])
    
    # Use normalized name datasets for comparison
    if last not in CL_NAMES_NORM["last"]:
        return False
    if gender == "male" and given not in CL_NAMES_NORM["male"]:
        return False
    if gender == "female" and given not in CL_NAMES_NORM["female"]:
        return False
    
    # Rule 3: Region exists - Chile uses "Region"
    # Normalize for consistent matching (handles NFD, smart quotes, whitespace)
    region = _norm_text(str(profile.get("state_or_region", "")))
    if region not in CL_ADMIN_NORM:
        return False
    
    # Rule 4: City exists in region
    # Normalize for consistent matching
    city = _norm_text(str(profile.get("city", "")))
    if city not in CL_ADMIN_NORM[region]["cities"]:
        return False
    
    city_data = CL_ADMIN_NORM[region]["cities"][city]
    
    # Rule 5: Street - Exact match (last comma-separated component)
    # Normalize for consistent matching
    street = _norm_text(str(profile.get("street_address", "")))
    if not street:
        return False
    
    # Ensure street address has comma separator (format: "{unit}, {street_name}")
    if "," not in street:
        return False
    
    # Exact street name is the last comma-separated component
    street_name = _norm_text(street.split(",")[-1])
    
    if street_name not in city_data:
        return False
    
    # Rule 6: Postal Code - Must be 7 digits, match exact street mapping, AND within region range
    postcode_str = str(profile.get("postal_code", "")).strip()
    if len(postcode_str) != 7 or not postcode_str.isdigit():
        return False
    postcode = int(postcode_str)
    
    # Postal Code must match exact street mapping
    expected = int(city_data[street_name])
    if postcode != expected:
        return False
    
    # Optional: keep range check as an extra invariant
    if not _postcode_in_region_range(CL_ADMIN_NORM[region], postcode):
        return False
    
    # Rule 7: Phone - Must be +56 + 9 digits (mobile starts with 9)
    phone = str(profile.get("phone", "")).strip()
    if not phone.startswith("+56"):
        return False
    
    # Extract digits after +56
    phone_digits = phone[3:].replace(" ", "").replace("-", "")
    if not phone_digits.isdigit():
        return False
    
    # Must be 9 digits total
    if len(phone_digits) != 9:
        return False
    
    # Mobile must start with 9
    if phone_digits[0] not in CL_MOBILE_PREFIX:
        return False
    
    # Rule 8: Birthday - ISO format (YYYY-MM-DD), valid date, age 18-100
    birthday = str(profile.get("birthday", ""))
    try:
        # Check format: YYYY-MM-DD
        if not re.match(r'^\d{4}-\d{2}-\d{2}$', birthday):
            return False
        
        birth_date = datetime.strptime(birthday, "%Y-%m-%d").date()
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


def generate_cl_profile(seed: Optional[int] = None, synthetic_mode: bool = True, today: Optional[date] = None) -> Dict[str, Any]:
    """
    Generate a complete Chile profile following strict administrative hierarchy.
    Flow: Region → City → Street → Postcode → Phone → Name → DOB
    
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)
    
    if today is None:
        today = CL_DETERMINISM_ANCHOR_TODAY if seed is not None else date.today()

    region = rng.choice(list(CL_ADMIN.keys()))
    region_data = CL_ADMIN[region]
    city = rng.choice(list(region_data["cities"].keys()))
    city_data = region_data["cities"][city]
    
    street_name = rng.choice(list(city_data.keys()))
    postcode = f"{city_data[street_name]:07d}"

    gender = rng.choice(["male", "female"])
    full_name = _generate_cl_name(rng, gender)

    phone = _generate_cl_phone(rng, synthetic_mode=synthetic_mode)
    birthday = _generate_cl_dob(rng, today, 25, 65)

    if synthetic_mode:
        unit = f"No. {rng.randint(1, 99)}, Test Area"
    else:
        unit = f"{rng.randint(1, 9999)}"
    
    street_address = f"{unit}, {street_name}"

    profile = {
        "country_iso_code": "CL",
        "country_name": get_country_name("CL"),
        "full_name": full_name,
        "city": city,
        "state_or_region": region,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postcode,
    }

    if not _validate_cl_profile(profile, today=today):
        raise RuntimeError("CL profile generation failed validation unexpectedly.")

    return profile


# Export postcode ranges for compatibility
CL_POSTCODE_RANGES = {
    region: data["postcode_ranges"]
    for region, data in CL_ADMIN.items()
}

