"""
Mexico (MX) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing states/cities/streets)
- City/Street -> exact CP (no +/- variation)
- Exact street match (no substring)
- Deterministic via seed (same seed => same output)

Phone rule:
  - Mobile (international): +521 + 10 digits (area code + local number)
  - Landline: +52 + 10 digits (area code + local number)
  Mobile Mexico requires +521 for international format (not +52).
"""
import random
from typing import Dict, Any, Optional
from datetime import date, timedelta

from .base import get_country_name


# Mexico administrative hierarchy (Estado -> Ciudad -> Streets with specific CP)
# Mexico CP: 5 digits
MX_ADMIN: Dict[str, Dict[str, Any]] = {
    "Ciudad de México": {
        "cp_ranges": [(1000, 16999)],
        "cities": {
            "Ciudad de México": {
                "Avenida Reforma": 6500,
                "Avenida Insurgentes": 6100,
                "Paseo de la Reforma": 6500,
                "Avenida Juárez": 6000,
                "Calle Madero": 6000,
            },
        },
    },
    "Jalisco": {
        "cp_ranges": [(44000, 49999)],
        "cities": {
            "Guadalajara": {
                "Avenida López Mateos": 44500,
                "Avenida Chapultepec": 44100,
                "Avenida Hidalgo": 44100,
            },
        },
    },
    "Nuevo León": {
        "cp_ranges": [(64000, 67999)],
        "cities": {
            "Monterrey": {
                "Avenida Constitución": 64000,
                "Avenida Revolución": 64000,
                "Avenida Garza Sada": 66220,
            },
        },
    },
    "Puebla": {
        "cp_ranges": [(72000, 75999)],
        "cities": {
            "Puebla": {
                "Avenida Reforma": 72000,
                "Boulevard 5 de Mayo": 72000,
                "Avenida Juárez": 72000,
            },
        },
    },
}

# City -> valid area codes (LADA) for geo-consistent phones (examples)
CITY_AREA_CODES = {
    "Ciudad de México": ["55"],
    "Guadalajara": ["33"],
    "Monterrey": ["81"],
    "Puebla": ["222"],
}

# Mexican names dataset
MX_NAMES = {
    "male": [
        "José", "Carlos", "Juan", "Luis", "Miguel", "Francisco", "Antonio",
        "Manuel", "Pedro", "Roberto", "Fernando", "Ricardo", "Daniel", "Alejandro",
        "Javier", "Eduardo", "Sergio", "Rafael", "Diego", "Ángel",
    ],
    "female": [
        "María", "Guadalupe", "Ana", "Carmen", "Laura", "Patricia", "Sofía",
        "Isabel", "Elena", "Mónica", "Alejandra", "Verónica", "Gabriela", "Rosa",
        "Lucía", "Andrea", "Natalia", "Claudia", "Diana", "Paula",
    ],
    "last": [
        "García", "Rodríguez", "López", "Martínez", "González", "Pérez", "Sánchez",
        "Ramírez", "Cruz", "Flores", "Gómez", "Morales", "Vázquez", "Reyes",
        "Hernández", "Torres", "Jiménez", "Díaz", "Ruiz", "Álvarez",
    ],
}


def _generate_mx_phone(rng: random.Random, city: str, mobile: bool = True) -> str:
    """
    Generate Mexico phone number:
      Mobile: +521 + (area code) + (local number) => exactly 10 digits after +521
      Landline: +52 + (area code) + (local number) => exactly 10 digits after +52
    - 2-digit area code => 8-digit local
    - 3-digit area code => 7-digit local
    Geo-consistent with city.
    """
    area_codes = CITY_AREA_CODES.get(city)
    if not area_codes:
        # Safe fallback: pick a common 2-digit area code (still 10 digits total)
        area_code = rng.choice(["55", "33", "81"])
    else:
        area_code = rng.choice(area_codes)

    local_len = 10 - len(area_code)
    local = "".join(str(rng.randint(0, 9)) for _ in range(local_len))
    
    # Mobile Mexico requires +521 for international format
    if mobile:
        return f"+521{area_code}{local}"
    else:
        return f"+52{area_code}{local}"


def _generate_mx_name(rng: random.Random, gender: str) -> str:
    first = rng.choice(MX_NAMES["male"] if gender == "male" else MX_NAMES["female"])
    last1 = rng.choice(MX_NAMES["last"])
    last2 = rng.choice(MX_NAMES["last"])
    return f"{first} {last1} {last2}"


def _safe_year_shift(d: date, years: int) -> date:
    """Safely shift a date by years, handling Feb 29 edge cases."""
    y = d.year + years
    try:
        return d.replace(year=y)
    except ValueError:
        # Feb 29 -> Feb 28 for non-leap years
        return d.replace(year=y, day=28)


def _generate_mx_dob(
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
    earliest = _safe_year_shift(today, -(max_age + 1)) + timedelta(days=1)
    latest = _safe_year_shift(today, -min_age)

    span = (latest - earliest).days
    dob = earliest + timedelta(days=rng.randint(0, span))  # inclusive
    return dob.strftime("%Y-%m-%d")


def _validate_mx_profile(profile: Dict[str, Any], today: Optional[date] = None) -> bool:
    """
    Auto-reject rules for MX profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Mexico standards:
    - Full Name: Latin + Spanish diacritics (á, é, í, ó, ú, ñ), 2-60 characters
    - State: Must be in MX_ADMIN (Mexico uses "Estado" / "State")
    - City: Must belong to state
    - Postal Code: 5 digits, must match street and state
    - Phone: Mobile +521 + 10 digits, Landline +52 + 10 digits
    - Birthday: ISO format (YYYY-MM-DD), valid date, age 18-100
    - Street: Street name + house number format (may contain Spanish diacritics)
    """
    import re
    from datetime import datetime, date as _date
    
    today = today or _date.today()
    
    # Rule 1: Full Name - Latin + Spanish diacritics, 2-60 characters
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 60:
        return False
    
    # Regex: Latin alphabet + Spanish diacritics + spaces
    # Spanish special chars: á, é, í, ó, ú, ñ (both uppercase and lowercase)
    if not re.match(r'^[A-Za-zÁÉÍÓÚÑáéíóúñ\s]{2,60}$', full_name):
        return False
    
    # Rule 2: Name must match gender
    gender = str(profile.get("gender", "")).lower().strip()
    if gender not in {"male", "female"}:
        return False
    
    name_parts = full_name.split()
    # Mexico names typically have first name + 2 last names (paternal + maternal)
    # But also accept 2 parts (first + last) for flexibility
    if len(name_parts) < 2:
        return False
    
    first = name_parts[0]
    if gender == "male" and first not in MX_NAMES["male"]:
        return False
    if gender == "female" and first not in MX_NAMES["female"]:
        return False
    
    # Rule 3: State exists - Mexico uses "Estado" / "State"
    state = str(profile.get("state_or_region", "")).strip()
    if state not in MX_ADMIN:
        return False
    
    # Rule 4: City exists in state
    city = str(profile.get("city", "")).strip()
    if city not in MX_ADMIN[state]["cities"]:
        return False
    
    # Rule 5: Postal Code - Must be 5 digits
    cp = str(profile.get("postal_code", "")).strip()
    if len(cp) != 5 or not cp.isdigit():
        return False
    cp_int = int(cp)
    
    # Validate postal code is in state cp_ranges
    state_data = MX_ADMIN[state]
    cp_matches = False
    for lo, hi in state_data["cp_ranges"]:
        if lo <= cp_int <= hi:
            cp_matches = True
            break
    
    if not cp_matches:
        return False
    
    # Rule 6: Street exact match (support "Street, number" format)
    street_address = str(profile.get("street_address", "")).strip()
    parts = street_address.split(",")
    if len(parts) < 2:
        return False
    street_name = parts[0].strip()
    
    city_data = MX_ADMIN[state]["cities"][city]
    if street_name not in city_data:
        return False
    
    # Rule 7: CP must match street exactly
    expected_cp = city_data[street_name]
    if cp_int != expected_cp:
        return False
    
    # Rule 8: Phone - Mobile: +521 + 10 digits, Landline: +52 + 10 digits
    phone = str(profile.get("phone", "")).strip()
    
    # Extract digits after country code
    phone_digits = phone.replace(" ", "").replace("-", "")
    
    # Check for mobile format (+521)
    if phone_digits.startswith("+521"):
        digits = phone_digits[4:]  # After +521
        if len(digits) != 10 or not digits.isdigit():
            return False
    # Check for landline format (+52)
    elif phone_digits.startswith("+52"):
        digits = phone_digits[3:]  # After +52
        if len(digits) != 10 or not digits.isdigit():
            return False
    else:
        return False
    
    # Phone geo check: must start with a valid city area code
    valid_area_codes = CITY_AREA_CODES.get(city, [])
    if valid_area_codes:
        ok = any(digits.startswith(ac) and (10 - len(ac)) in (7, 8) for ac in valid_area_codes)
        if not ok:
            return False
    
    # Rule 9: Birthday - ISO format (YYYY-MM-DD), valid date, age 18-100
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


def generate_mx_profile(seed: Optional[int] = None, today: Optional[date] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed + same today => same output 100%
    - No seed => random but still always passes validation
    - If today is not provided, uses date.today() (may vary by day)
    """
    rng = random.Random(seed)
    today = today or date.today()

    state = rng.choice(list(MX_ADMIN.keys()))
    state_data = MX_ADMIN[state]

    city = rng.choice(list(state_data["cities"].keys()))
    city_data = state_data["cities"][city]

    street_name = rng.choice(list(city_data.keys()))
    cp = f"{city_data[street_name]:05d}"

    gender = rng.choice(["male", "female"])
    full_name = _generate_mx_name(rng, gender)

    # Generate mobile phone (use +521 format for international)
    phone = _generate_mx_phone(rng, city, mobile=True)
    birthday = _generate_mx_dob(rng, 25, 65, today=today)

    street_number = rng.randint(1, 9999)
    street_address = f"{street_name}, {street_number}"

    profile = {
        "country_iso_code": "MX",
        "country_name": get_country_name("MX"),
        "full_name": full_name,
        "city": city,
        "state_or_region": state,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": cp,
    }

    if not _validate_mx_profile(profile, today=today):
        raise RuntimeError("MX profile generation failed validation unexpectedly.")

    return profile


# Export CP ranges for compatibility
MX_CP_RANGES = {
    state: data["cp_ranges"]
    for state, data in MX_ADMIN.items()
}
