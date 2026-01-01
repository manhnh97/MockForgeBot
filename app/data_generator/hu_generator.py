"""
Hungary (HU) specific data generation logic.
Deterministic/seedable generator - same seed => same output 100%.
COUNTRY-ISOLATED GENERATOR - No mixing regions/cities/streets.
"""
import random
from typing import Dict, Any, Optional
from datetime import date, datetime, timedelta

from .base import get_country_name


HU_ADMIN = {
    "Budapest": {
        "postcode_ranges": [(1011, 1239)],
        "cities": {
            "Budapest": [
                "Andrássy út", "Rákóczi út", "Váci utca", "Kossuth Lajos tér", "Bartók Béla út",
                "Nagykörút", "Dohány utca", "Király utca", "Széchenyi István tér"
            ]
        }
    },
    "Pest": {
        "postcode_ranges": [(2000, 2999)],
        "cities": {
            "Szentendre": [
                "Dumtsa Jenő utca", "Fő tér", "Bogdányi út", "Kossuth Lajos utca"
            ],
            "Gödöllő": [
                "Szabadság út", "Dózsa György út", "Széchenyi István út", "Kossuth Lajos út"
            ],
            "Érd": [
                "Fő utca", "Kossuth Lajos utca", "Szabadság tér"
            ]
        }
    },
    "Győr-Moson-Sopron": {
        "postcode_ranges": [(9000, 9499)],
        "cities": {
            "Győr": [
                "Baross Gábor út", "Szent István út", "Árpád út", "Rákóczi Ferenc út"
            ],
            "Sopron": [
                "Várkerület", "Fő tér", "Új utca", "Széchenyi tér"
            ]
        }
    },
    "Hajdú-Bihar": {
        "postcode_ranges": [(4000, 4499)],
        "cities": {
            "Debrecen": [
                "Piac utca", "Kossuth utca", "Egyetem tér", "Nagyerdei körút",
                "Péterfia utca", "Széchenyi utca"
            ]
        }
    },
    "Borsod-Abaúj-Zemplén": {
        "postcode_ranges": [(3500, 3999)],
        "cities": {
            "Miskolc": [
                "Széchenyi István út", "Fő utca", "Kossuth Lajos utca", "Széchenyi tér"
            ]
        }
    },
    "Csongrád-Csanád": {
        "postcode_ranges": [(6000, 6999)],
        "cities": {
            "Szeged": [
                "Dugonics tér", "Kossuth Lajos sugárút", "Széchenyi tér", "Dóm tér"
            ]
        }
    },
    "Baranya": {
        "postcode_ranges": [(7600, 7999)],
        "cities": {
            "Pécs": [
                "Rákóczi út", "Szent István tér", "Király utca", "Fő utca"
            ]
        }
    }
}

HU_NAMES = {
    "male": [
        "Gábor", "László", "Péter", "Tamás", "Balázs", "Zoltán", "András",
        "Máté", "Dávid", "Bence", "Levente", "Márk", "Ádám", "Dániel",
        "János", "István", "Ferenc", "József", "Mihály", "Sándor"
    ],
    "female": [
        "Anna", "Katalin", "Eszter", "Zsófia", "Judit", "Krisztina", "Réka",
        "Mária", "Erika", "Andrea", "Gabriella", "Nóra", "Petra", "Laura",
        "Viktória", "Barbara", "Dorottya", "Fanni", "Lili", "Emma"
    ],
    "last": [
        "Nagy", "Kovács", "Tóth", "Szabó", "Horváth", "Varga", "Kiss",
        "Molnár", "Németh", "Farkas", "Balogh", "Papp", "Takács", "Juhász",
        "Lakatos", "Mészáros", "Oláh", "Simon", "Rácz", "Fekete"
    ]
}

HU_MOBILE_PREFIX = ["20", "30", "70"]


def _pick_hu_postcode(region_data: Dict, rng: random.Random) -> str:
    lo, hi = rng.choice(region_data["postcode_ranges"])
    return f"{rng.randint(lo, hi):04d}"


def _generate_hu_phone(rng: random.Random) -> str:
    prefix = rng.choice(HU_MOBILE_PREFIX)
    rest = "".join(str(rng.randint(0, 9)) for _ in range(7))
    return f"+36{prefix}{rest}"


def _generate_hu_name(gender: str, rng: random.Random) -> str:
    if gender.lower() == "male":
        first_name = rng.choice(HU_NAMES["male"])
    else:
        first_name = rng.choice(HU_NAMES["female"])
    last_name = rng.choice(HU_NAMES["last"])
    return f"{first_name} {last_name}"


def _safe_year_shift(d: date, years: int) -> date:
    """Safely shift a date by N years, handling Feb 29 edge cases."""
    y = d.year + years
    try:
        return d.replace(year=y)
    except ValueError:
        return d.replace(year=y, day=28)  # Feb 29 -> Feb 28


def _generate_hu_dob(rng: random.Random, min_age: int = 25, max_age: int = 65, today: Optional[date] = None) -> str:
    """Generate DOB ensuring age is strictly in [min_age, max_age] range."""
    today = today or date.today()
    earliest = _safe_year_shift(today, -(max_age + 1)) + timedelta(days=1)
    latest = _safe_year_shift(today, -min_age)
    span = (latest - earliest).days
    dob = earliest + timedelta(days=rng.randint(0, span))  # inclusive
    return dob.strftime("%Y-%m-%d")


def _validate_hu_profile(profile: Dict[str, Any], today: Optional[date] = None) -> bool:
    """
    Auto-reject rules for HU profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Hungary standards:
    - Full Name: Latin + Hungarian diacritics (á, é, í, ó, ö, ő, ú, ü, ű), 2-50 characters
    - County: Must be in HU_ADMIN (Hungary uses "County" / "megye" not "State")
    - City: Must belong to county, may contain Hungarian diacritics
    - Postal Code: 4 digits, must be within county postcode_ranges
    - Phone: +36 + mobile (20/30/70) + 7 digits = 9 digits total
    - Birthday: ISO format (YYYY-MM-DD), valid date, age 18-100
    - Street: Street name + house number format (may contain Hungarian diacritics)
    """
    import re
    
    # Rule 1: Full Name - Latin + Hungarian diacritics, 2-50 characters
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 50:
        return False
    
    # Regex: Latin alphabet + Hungarian diacritics + spaces
    # Hungarian special chars: á, é, í, ó, ö, ő, ú, ü, ű (both uppercase and lowercase)
    if not re.match(r'^[A-Za-zÁÉÍÓÖŐÚÜŰáéíóöőúüű\s]{2,50}$', full_name):
        return False
    
    # Rule 2: Name must match gender
    gender = str(profile.get("gender", "")).lower().strip()
    if gender not in {"male", "female"}:
        return False
    
    parts = full_name.split()
    if not parts:
        return False
    
    first_name = parts[0]
    if gender == "male":
        if first_name not in HU_NAMES["male"]:
            return False
    elif gender == "female":
        if first_name not in HU_NAMES["female"]:
            return False
    
    # Rule 3: County exists - Hungary uses "County" / "megye" not "State"
    county = str(profile.get("state_or_region", "")).strip()
    if county not in HU_ADMIN:
        return False
    
    # Rule 4: City exists in county
    city = str(profile.get("city", "")).strip()
    if city not in HU_ADMIN[county]["cities"]:
        return False
    
    # Rule 5: Postal Code - Must be 4 digits
    postcode = str(profile.get("postal_code", "")).strip()
    if len(postcode) != 4 or not postcode.isdigit():
        return False
    postcode_int = int(postcode)
    
    # Validate postal code is in county postcode_ranges
    county_data = HU_ADMIN[county]
    postcode_matches = False
    for lo, hi in county_data["postcode_ranges"]:
        if lo <= postcode_int <= hi:
            postcode_matches = True
            break
    
    if not postcode_matches:
        return False
    
    # Rule 6: Street validation - exact match after stripping house number
    street = str(profile.get("street_address", "")).strip()
    if not street:
        return False
    
    street_parts = street.split()
    if len(street_parts) < 2:
        return False
    
    # Extract street name by stripping trailing house number
    if not street_parts[-1].isdigit():
        return False
    
    street_name = " ".join(street_parts[:-1])
    
    # Exact match with casefold() for proper Hungarian diacritic handling
    valid_streets = {s.casefold() for s in HU_ADMIN[county]["cities"][city]}
    if street_name.casefold() not in valid_streets:
        return False
    
    # Rule 7: Phone - Must be +36 + mobile (20/30/70) + 7 digits
    phone = str(profile.get("phone", "")).strip()
    if not phone.startswith("+36"):
        return False
    
    # Extract digits after +36
    phone_digits = phone[3:].replace(" ", "").replace("-", "")
    
    # HU mobile: +36 + (20/30/70) + 7 digits => 9 digits after +36
    if len(phone_digits) != 9 or not phone_digits.isdigit():
        return False
    
    # Mobile must start with 20, 30, or 70
    if phone_digits[:2] not in HU_MOBILE_PREFIX:
        return False
    
    # Rule 8: Birthday - ISO format (YYYY-MM-DD), valid date, age 18-100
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


def generate_hu_profile(*, seed: Optional[int] = None, today: Optional[date] = None) -> Dict[str, Any]:
    """
    Deterministic HU profile generator.
    Same seed => same profile 100%.
    Pass today for deterministic date-dependent fields (DOB, age validation).
    """
    rng = random.Random(seed)

    region = rng.choice(list(HU_ADMIN.keys()))
    region_data = HU_ADMIN[region]

    city = rng.choice(list(region_data["cities"].keys()))
    street_name = rng.choice(region_data["cities"][city])

    postcode = _pick_hu_postcode(region_data, rng)

    gender = rng.choice(["male", "female"])
    full_name = _generate_hu_name(gender, rng)

    phone = _generate_hu_phone(rng)
    birthday = _generate_hu_dob(rng, 25, 65, today=today)

    street_number = rng.randint(1, 199)
    street_address = f"{street_name} {street_number}"

    profile = {
        "country_iso_code": "HU",
        "country_name": get_country_name("HU"),
        "full_name": full_name,
        "city": city,
        "state_or_region": region,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postcode,
    }

    if not _validate_hu_profile(profile, today=today):
        raise RuntimeError("Generated HU profile failed validation (bug).")

    return profile


HU_POSTCODE_RANGES = {
    region: data["postcode_ranges"]
    for region, data in HU_ADMIN.items()
}
