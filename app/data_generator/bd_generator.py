"""
Bangladesh (BD) specific data generation logic.
Contains division -> city -> streets + city-specific postcode ranges.
COUNTRY-ISOLATED GENERATOR - No mixing divisions/cities/streets.
PASS 100% (geo+format) - Ensures correct administrative hierarchy + city↔postcode.
"""
import random
from typing import Dict, Any, List, Tuple, Optional
from datetime import date, timedelta

from .base import get_country_name

# Determinism anchor for seeded runs
BD_DETERMINISM_ANCHOR_TODAY = date(2026, 1, 1)


# Bangladesh administrative hierarchy (Division -> City -> Streets + Postcode Ranges)
# CRITICAL:
# - Streets must belong to city
# - City must belong to division
# - Postcode must belong to city (NOT just division)
# - Bangladesh postcodes: 4 digits
BD_ADMIN: Dict[str, Dict[str, Any]] = {
    "Dhaka": {
        "postcode_ranges": [(1000, 1999)],  # compatibility / broad
        "cities": {
            "Dhaka": {
                "postcode_ranges": [(1000, 1299)],
                "streets": [
                    "Mirpur Road", "Gulshan Avenue", "Airport Road", "Elephant Road",
                    "Dhanmondi Road", "Banani Road", "Uttara Avenue", "Tejgaon Road",
                ],
            },
            "Gazipur": {
                "postcode_ranges": [(1700, 1751)],
                "streets": ["Tongi Road", "Board Bazar Road", "Kaliakair Road", "Kapasia Road"],
            },
            "Narayanganj": {
                "postcode_ranges": [(1400, 1451)],
                "streets": ["Bandar Road", "Chashara Road", "Siddhirganj Road"],
            },
        },
    },
    "Chattogram": {
        "postcode_ranges": [(3000, 4999)],  # compatibility / broad
        "cities": {
            "Chattogram": {
                "postcode_ranges": [(4000, 4399)],
                "streets": [
                    "Agrabad Access Road", "Station Road", "O R Nizam Road",
                    "GEC Circle", "Cox's Bazar Road", "Port Road",
                ],
            },
            "Cox's Bazar": {
                "postcode_ranges": [(4700, 4799)],
                "streets": ["Hotel Motel Zone Road", "Main Road", "Beach Road", "Kolatoli Road"],
            },
            "Cumilla": {
                "postcode_ranges": [(3500, 3599)],
                "streets": ["Kandirpar Road", "Dhaka Road", "Cumilla Road"],
            },
        },
    },
    "Khulna": {
        "postcode_ranges": [(7000, 9999)],  # compatibility / broad
        "cities": {
            "Khulna": {
                "postcode_ranges": [(9000, 9299)],
                "streets": ["KDA Avenue", "Jail Road", "Khan Jahan Ali Road", "Sonadanga Road"],
            },
            "Jessore": {
                "postcode_ranges": [(7400, 7471)],
                "streets": ["Railgate Road", "Chanchra Road", "Benapole Road", "Chuadanga Road"],
            },
            "Bagerhat": {
                "postcode_ranges": [(9300, 9385)],
                "streets": ["Rupsha Road", "Mongla Road"],
            },
        },
    },
    "Rajshahi": {
        "postcode_ranges": [(5000, 6999)],  # compatibility / broad
        "cities": {
            "Rajshahi": {
                "postcode_ranges": [(6200, 6299)],
                "streets": ["Shaheb Bazar Road", "Kazihata Road", "Laxmipur Road"],
            },
            "Bogra": {
                "postcode_ranges": [(5800, 5899)],
                "streets": ["Station Road", "Sherpur Road", "Adamdighi Road"],
            },
        },
    },
    "Sylhet": {
        "postcode_ranges": [(3000, 3999)],  # compatibility / broad
        "cities": {
            "Sylhet": {
                "postcode_ranges": [(3100, 3199)],
                "streets": ["Zindabazar Road", "Bandar Bazar Road", "Kumarpara Road"],
            },
            "Moulvibazar": {
                "postcode_ranges": [(3200, 3299)],
                "streets": ["Station Road", "Court Road"],
            },
        },
    },
    "Rangpur": {
        "postcode_ranges": [(5000, 5999)],  # compatibility / broad
        "cities": {
            "Rangpur": {
                "postcode_ranges": [(5400, 5499)],
                "streets": ["Station Road", "Khanpur Road", "Lalbagh Road"],
            },
        },
    },
}

# Bangladesh names dataset
BD_NAMES = {
    "male": [
        "Rahim", "Karim", "Hasan", "Sajid", "Arif", "Imran", "Fahim",
        "Rashid", "Kamal", "Shahid", "Tariq", "Nazrul", "Rafiq", "Jamil",
        "Mahmud", "Ashraf", "Farid", "Nasir", "Shafiq", "Azad"
    ],
    "female": [
        "Ayesha", "Nusrat", "Fatema", "Mim", "Sadia", "Jannat", "Raisa",
        "Fatima", "Rashida", "Sharmin", "Tasnim", "Nazma", "Rokeya", "Salma",
        "Nasreen", "Shabnam", "Farzana", "Mahmuda", "Shirin", "Ruma"
    ],
    "last": [
        "Ahmed", "Islam", "Hossain", "Chowdhury", "Rahman", "Khan", "Miah",
        "Ali", "Hasan", "Uddin", "Haque", "Siddique", "Alam",
    ],
}

# Bangladesh mobile phone operator prefixes (after +880)
# Current active operators (2024):
# 015 = Teletalk
# 016 = Airtel
# 017 = Grameenphone (most popular)
# 018 = Robi
# 019 = Banglalink
# Format: +880 + 2-digit prefix (15-19) + 8 digits
BD_MOBILE_PREFIXES: List[str] = ["15", "16", "17", "18", "19"]


def _pick_bd_postcode_from_ranges(rng: random.Random, ranges: List[Tuple[int, int]]) -> str:
    lo, hi = rng.choice(ranges)
    return f"{rng.randint(lo, hi):04d}"


def _normalize_phone(phone: str) -> str:
    return phone.replace(" ", "").replace("-", "")


def _generate_bd_phone(rng: random.Random) -> str:
    """
    +880 + 2-digit prefix (15-19) + 8 digits => +8801721732599
    Example: +8801721732599
    """
    prefix = rng.choice(BD_MOBILE_PREFIXES)  # 2 digits (15-19)
    rest = "".join(str(rng.randint(0, 9)) for _ in range(8))
    return f"+880{prefix}{rest}"


def _generate_bd_name(rng: random.Random, gender: str) -> str:
    if gender.lower() == "male":
        first_name = rng.choice(BD_NAMES["male"])
    else:
        first_name = rng.choice(BD_NAMES["female"])
    last_name = rng.choice(BD_NAMES["last"])
    return f"{first_name} {last_name}"


def _safe_year_shift(d: date, years: int) -> date:
    """Safely shift a date by years, handling Feb 29 edge cases."""
    y = d.year + years
    try:
        return d.replace(year=y)
    except ValueError:
        # Handle Feb 29 -> Feb 28 for non-leap years
        return d.replace(year=y, day=28)


def _generate_bd_dob(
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


def _extract_bd_road(street_address: str) -> str:
    """
    Our generator uses: "House {house}, {block}, {road}"
    So the road is the last comma-separated component.
    """
    parts = [p.strip() for p in street_address.split(",") if p.strip()]
    return parts[-1] if parts else ""


def _validate_bd_profile(profile: Dict[str, Any], today: Optional[date] = None) -> bool:
    """
    Auto-reject rules for BD profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Bangladesh standards:
    - Full Name: Latin letters + spaces, 2-50 characters
    - Division: Must be in BD_ADMIN (Bangladesh uses "Division" not "State")
    - City: Must belong to division
    - Postal Code: 4 digits, must be within city postcode_ranges
    - Phone: +880 + 2-digit prefix (15-19) + 8 digits
      Format: +880(15|16|17|18|19)\\d{8} (e.g., +8801721732599)
    - Birthday: ISO format (YYYY-MM-DD), valid date, age 18-100
    - Street: Complex format "House X, Block Y, Road Name", road must match city streets
    """
    import re
    from datetime import datetime, date as _date
    
    today = today or _date.today()
    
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
        if first_name not in BD_NAMES["male"]:
            return False
    elif gender == "female":
        if first_name not in BD_NAMES["female"]:
            return False
    
    # Rule 3: Division exists - Bangladesh uses "Division" not "State"
    # Valid values: Dhaka, Chattogram, Khulna, Rajshahi, Sylhet, Rangpur
    division = str(profile.get("state_or_region", "")).strip()
    if division not in BD_ADMIN:
        return False
    
    div_data = BD_ADMIN[division]
    
    # Rule 4: City exists in division
    city = str(profile.get("city", "")).strip()
    if city not in div_data["cities"]:
        return False
    
    city_data = div_data["cities"][city]
    
    # Rule 5: Postal Code - Must be 4 digits
    postcode = str(profile.get("postal_code", "")).strip()
    if len(postcode) != 4 or not postcode.isdigit():
        return False
    
    postcode_int = int(postcode)
    
    # Rule 6: Postcode must be in CITY range (cross-field validation)
    if not any(lo <= postcode_int <= hi for lo, hi in city_data["postcode_ranges"]):
        return False
    
    # Rule 7: Phone - Must be +880 + 2-digit prefix (15-19) + 8 digits
    # Format: +880(15|16|17|18|19)\d{8}
    phone = _normalize_phone(str(profile.get("phone", "")))
    if not re.fullmatch(r"\+880(15|16|17|18|19)\d{8}", phone):
        return False
    
    # Rule 8: Street must match City streets exactly
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address:
        return False
    
    road = _extract_bd_road(street_address)
    if road not in city_data["streets"]:
        return False
    
    # Rule 9: Birthday - ISO format (YYYY-MM-DD), valid date, age 18-100
    birthday = str(profile.get("birthday", ""))
    try:
        # Check format: YYYY-MM-DD
        if not re.match(r'^\d{4}-\d{2}-\d{2}$', birthday):
            return False
        
        birth_date = datetime.strptime(birthday, "%Y-%m-%d").date()
        if birth_date > today:
            return False
        age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
        
        # Age must be between 18 and 100
        if age < 18 or age > 100:
            return False
        
        # Check for invalid dates (e.g., Feb 29 in non-leap years)
        if birth_date.month == 2 and birth_date.day == 29:
            # Check if it's a leap year
            if not (birth_date.year % 4 == 0 and (birth_date.year % 100 != 0 or birth_date.year % 400 == 0)):
                return False
    except (ValueError, TypeError):
        return False
    
    return True


def generate_bd_profile(seed: Optional[int] = None, today: Optional[date] = None) -> Dict[str, Any]:
    """
    Generate a complete Bangladesh profile following strict administrative hierarchy.
    Flow: Division → City → Street → City-Postcode → Phone → Name → DOB
    
    Deterministic generator:
    - Same seed => same output 100% (time-stable via anchor)
    - No seed => random but still always passes validation
    
    Args:
        seed: Random seed for deterministic generation
        today: Reference date for DOB calculation (default: anchor date if seeded, else date.today())
    """
    rng = random.Random(seed)
    
    if today is None:
        today = BD_DETERMINISM_ANCHOR_TODAY if seed is not None else date.today()
    max_attempts = 50
    for attempt in range(max_attempts):
        division = rng.choice(list(BD_ADMIN.keys()))
        div_data = BD_ADMIN[division]

        city = rng.choice(list(div_data["cities"].keys()))
        city_data = div_data["cities"][city]

        # Validate city_data has required fields
        if not city_data.get("streets") or not city_data.get("postcode_ranges"):
            continue

        road = rng.choice(city_data["streets"])
        
        # Ensure postcode_ranges is not empty
        if not city_data["postcode_ranges"]:
            continue
        postcode = _pick_bd_postcode_from_ranges(rng, city_data["postcode_ranges"])

        gender = rng.choice(["male", "female"])
        full_name = _generate_bd_name(rng, gender)

        phone = _generate_bd_phone(rng)
        birthday = _generate_bd_dob(rng, today, 25, 65)

        house = rng.randint(1, 200)
        block = rng.choice(["Block A", "Block B", "Block C", "Sector 1", "Sector 3", "Sector 7", "Sector 11"])
        street_address = f"House {house}, {block}, {road}"

        profile = {
            "country_iso_code": "BD",
            "country_name": get_country_name("BD"),
            "full_name": full_name,
            "city": city,
            "state_or_region": division,
            "gender": gender,
            "birthday": birthday,
            "phone": phone,
            "street_address": street_address,
            "postal_code": postcode,
        }

        if _validate_bd_profile(profile, today=today):
            return profile

    # If all attempts failed, try one more time with a known good combination
    division = rng.choice(list(BD_ADMIN.keys()))
    div_data = BD_ADMIN[division]
    city = rng.choice(list(div_data["cities"].keys()))
    city_data = div_data["cities"][city]
    
    if city_data.get("streets") and city_data.get("postcode_ranges"):
        road = rng.choice(city_data["streets"])
        postcode = _pick_bd_postcode_from_ranges(rng, city_data["postcode_ranges"])
        gender = rng.choice(["male", "female"])
        full_name = _generate_bd_name(rng, gender)
        phone = _generate_bd_phone(rng)
        birthday = _generate_bd_dob(rng, today, 25, 65)
        house = rng.randint(1, 200)
        block = rng.choice(["Block A", "Block B", "Block C"])
        street_address = f"House {house}, {block}, {road}"
        
        profile = {
            "country_iso_code": "BD",
            "country_name": get_country_name("BD"),
            "full_name": full_name,
            "city": city,
            "state_or_region": division,
            "gender": gender,
            "birthday": birthday,
            "phone": phone,
            "street_address": street_address,
            "postal_code": postcode,
        }
        
        # Fallback must also pass validation
        if not _validate_bd_profile(profile, today=today):
            raise RuntimeError("BD fallback profile failed validation unexpectedly.")
        return profile

    raise RuntimeError("BD profile generation failed validation unexpectedly.")


# Export postcode ranges for compatibility (division-level)
BD_POSTCODE_RANGES = {
    division: data["postcode_ranges"]
    for division, data in BD_ADMIN.items()
}
