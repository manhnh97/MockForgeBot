"""
Austria (AT) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing Bundesländer/cities/streets)
- City/Street -> exact PLZ (no +/- variation)
- Exact street match (no substring)
- Deterministic via seed (same seed => same output)
"""
import random
from typing import Dict, Any, Optional
from datetime import date

from .base import get_country_name


# Austria administrative hierarchy (Bundesland -> City -> Streets with specific postcodes)
# Each street has a specific postcode for accuracy
# Austria postcodes (PLZ): 4 digits
AT_ADMIN: Dict[str, Dict[str, Any]] = {
    "Wien": {
        "postcode_ranges": [(1010, 1230)],
        "cities": {
            "Wien": {
                "Kärntner Straße": 1010,
                "Graben": 1010,
                "Mariahilfer Straße": 1060,
                "Ringstraße": 1010,
                "Stephansplatz": 1010,
                "Naschmarkt": 1060,
                "Praterstraße": 1020,
                "Landstraßer Hauptstraße": 1030,
            }
        },
    },
    "Steiermark": {
        "postcode_ranges": [(8010, 8054)],
        "cities": {
            "Graz": {
                "Hauptplatz": 8010,
                "Herrengasse": 8010,
                "Sporgasse": 8010,
                "Annenstraße": 8020,
            }
        },
    },
    "Oberösterreich": {
        "postcode_ranges": [(4020, 4040)],
        "cities": {
            "Linz": {
                "Hauptplatz": 4020,
                "Landstraße": 4020,
                "Herrenstraße": 4020,
            }
        },
    },
    "Tirol": {
        "postcode_ranges": [(6020, 6020), (6010, 6010)],
        "cities": {
            "Innsbruck": {
                "Maria-Theresien-Straße": 6020,
                "Herzog-Friedrich-Straße": 6020,
                "Anichstraße": 6020,
            }
        },
    },
    "Salzburg": {
        "postcode_ranges": [(5020, 5020)],
        "cities": {
            "Salzburg": {
                "Getreidegasse": 5020,
                "Linzer Gasse": 5020,
                "Alter Markt": 5020,
            }
        },
    },
}

# Fix postcode_ranges so they always cover included city street codes (100% pass)
def _recompute_bundesland_ranges(bundesland_data: Dict[str, Any]) -> None:
    codes = []
    for city_data in bundesland_data["cities"].values():
        for plz in city_data.values():
            codes.append(int(plz))
    if not codes:
        bundesland_data["postcode_ranges"] = [(0, 0)]
        return
    # Create one inclusive range (min..max) for strict range validation
    bundesland_data["postcode_ranges"] = [(min(codes), max(codes))]


for _b, _bd in AT_ADMIN.items():
    _recompute_bundesland_ranges(_bd)


# Austrian names dataset
AT_NAMES = {
    "male": [
        "Max", "Paul", "Lukas", "Jonas", "Felix", "Leon", "Tobias",
        "Noah", "Emil", "Anton", "Theo", "Ben", "Finn", "Henry",
        "Elias", "Louis", "Milan", "Matteo", "Liam", "Julian",
    ],
    "female": [
        "Anna", "Marie", "Laura", "Lena", "Sophie", "Lea", "Julia",
        "Emma", "Mia", "Hannah", "Emilia", "Lina", "Clara", "Mila",
        "Amelie", "Ella", "Frieda", "Ida", "Luisa", "Mathilda",
    ],
    "last": [
        "Gruber", "Huber", "Bauer", "Wagner", "Müller", "Pichler", "Steiner",
        "Fischer", "Weber", "Schmid", "Hofer", "Berger", "Fuchs", "Eder",
        "Leitner", "Mayer", "Binder", "Wimmer", "Schwarz", "Schuster",
    ],
}

# Austria mobile phone prefixes (after +43): 6xx/7xx
AT_MOBILE_PREFIX = [
    "650", "660", "664", "670", "676", "677", "678", "679",
    "680", "681", "688", "690", "699",
]

# Pick any stable anchor you like for seeded determinism.
# You can also remove this constant and require the caller to pass `today`.
AT_DETERMINISM_ANCHOR_TODAY = date(2026, 1, 1)


def _generate_at_phone(rng: random.Random) -> str:
    # Austria mobile: +43 + 6xx + 7 digits = 10 digits total after +43
    prefix = rng.choice(AT_MOBILE_PREFIX)  # 3 digits
    rest = "".join(str(rng.randint(0, 9)) for _ in range(7))  # 7 digits
    return f"+43{prefix}{rest}"


def _generate_at_name(rng: random.Random, gender: str) -> str:
    first = rng.choice(AT_NAMES["male"] if gender == "male" else AT_NAMES["female"])
    last = rng.choice(AT_NAMES["last"])
    return f"{first} {last}"


def _generate_at_dob(
    rng: random.Random,
    today: date,
    min_age: int = 25,
    max_age: int = 65
) -> str:
    birth_year = today.year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _validate_at_profile(profile: Dict[str, Any], today: Optional[date] = None) -> bool:
    """
    Auto-reject rules for AT profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Austria standards:
    - Full Name: Latin + German diacritics (ä, ö, ü, ß) + spaces, 2-50 chars
    - Bundesland: Must be in AT_ADMIN (Austria uses "Bundesland" / "State")
    - City: Must belong to Bundesland
    - Postal Code (PLZ): 4 digits, must match exact street and be within Bundesland range
    - Phone: +43 + mobile (6xx) + 7 digits = 10 digits total
    - Birthday: ISO format (YYYY-MM-DD), valid date, age 18-100
    - Street: Street name + house number format, supports German diacritics (ä, ö, ü, ß)
    """
    import re
    from datetime import datetime, date as _date
    
    today = today or _date.today()
    
    # Rule 1: Full Name - Latin + German diacritics + spaces, 2-50 characters
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 50:
        return False
    
    # Regex: Latin alphabet + German diacritics + spaces
    # German special chars: ä, ö, ü, ß, ẞ (both uppercase and lowercase)
    if not re.match(r'^[A-Za-zÄÖÜäöüßẞ\s]{2,50}$', full_name):
        return False
    
    # Rule 2: Name must match gender
    gender = str(profile.get("gender", "")).lower().strip()
    if gender not in {"male", "female"}:
        return False
    
    name_parts = full_name.split()
    if len(name_parts) < 2:
        return False
    
    first = name_parts[0]
    if gender == "male" and first not in AT_NAMES["male"]:
        return False
    if gender == "female" and first not in AT_NAMES["female"]:
        return False
    
    # Rule 3: Bundesland exists - Austria uses "Bundesland" / "State"
    # Valid values: Wien, Steiermark, Oberösterreich, Tirol, Salzburg, etc.
    bundesland = str(profile.get("state_or_region", "")).strip()
    if bundesland not in AT_ADMIN:
        return False
    
    bundesland_data = AT_ADMIN[bundesland]
    
    # Rule 4: City exists in Bundesland
    city = str(profile.get("city", "")).strip()
    if city not in bundesland_data["cities"]:
        return False
    
    # Rule 5: Street exact match (generator is "{street} {number}")
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address:
        return False
    
    parts = street_address.split()
    if len(parts) < 2:
        return False
    
    # Validate house number: must be numeric and within generator range (1-220)
    house = parts[-1]
    if not house.isdigit():
        return False
    house_int = int(house)
    if not (1 <= house_int <= 220):
        return False
    
    street_name = " ".join(parts[:-1])  # all but house number
    
    city_data = bundesland_data["cities"][city]
    if street_name not in city_data:
        return False
    
    # Rule 6: Postal Code (PLZ) - Must be 4 digits
    plz = str(profile.get("postal_code", "")).strip()
    if len(plz) != 4 or not plz.isdigit():
        return False
    plz_int = int(plz)
    
    # Rule 7: Exact PLZ mapping - postal code must match exact street
    expected_plz = int(city_data[street_name])
    if plz_int != expected_plz:
        return False
    
    # Rule 8: PLZ must be within Bundesland range(s)
    if not any(lo <= plz_int <= hi for lo, hi in bundesland_data["postcode_ranges"]):
        return False
    
    # Rule 9: Phone - Must be +43 + mobile (6xx) + 7 digits
    # Austria mobile: domestic 06xx, international +436xx
    phone = str(profile.get("phone", "")).strip()
    if not phone.startswith("+43"):
        return False
    
    # Extract digits after +43
    phone_digits = phone[3:].replace(" ", "").replace("-", "")
    
    # Must be exactly 10 digits total (3-digit prefix + 7 more digits)
    if len(phone_digits) != 10 or not phone_digits.isdigit():
        return False
    
    # First 3 digits must be in AT_MOBILE_PREFIX (6xx/7xx)
    if phone_digits[:3] not in AT_MOBILE_PREFIX:
        return False
    
    # Rule 10: Birthday - ISO format (YYYY-MM-DD), valid date, age 18-100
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


def generate_at_profile(seed: Optional[int] = None, today: Optional[date] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    # Freeze 'today' for seeded determinism; keep real today for non-seeded randomness.
    if today is None:
        today = AT_DETERMINISM_ANCHOR_TODAY if seed is not None else date.today()

    bundesland = rng.choice(list(AT_ADMIN.keys()))
    bundesland_data = AT_ADMIN[bundesland]

    city = rng.choice(list(bundesland_data["cities"].keys()))
    city_data = bundesland_data["cities"][city]

    street_name = rng.choice(list(city_data.keys()))
    plz = f"{int(city_data[street_name]):04d}"  # 4 digits for Austria

    gender = rng.choice(["male", "female"])
    full_name = _generate_at_name(rng, gender)

    phone = _generate_at_phone(rng)
    birthday = _generate_at_dob(rng, today, 25, 65)

    street_number = rng.randint(1, 220)
    street_address = f"{street_name} {street_number}"

    profile = {
        "country_iso_code": "AT",
        "country_name": get_country_name("AT"),
        "full_name": full_name,
        "city": city,
        "state_or_region": bundesland,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": plz,
    }

    if not _validate_at_profile(profile, today=today):
        raise RuntimeError("AT profile generation failed validation unexpectedly.")

    return profile


# Export postcode ranges for compatibility
AT_POSTCODE_RANGES = {bundesland: data["postcode_ranges"] for bundesland, data in AT_ADMIN.items()}

