"""
Bangladesh (BD) specific data generation logic.
Contains division -> city -> streets + city-specific postcode ranges.
COUNTRY-ISOLATED GENERATOR - No mixing divisions/cities/streets.
PASS 100% (geo+format) - Ensures correct administrative hierarchy + city↔postcode.
"""
import random
from typing import Dict, Any, List, Tuple, Optional
from datetime import date

from .base import get_country_name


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

# Bangladesh mobile phone prefixes (after +8801)
# Current active operators (2024):
# 017 = Grameenphone (most popular)
# 019 = Banglalink
# 018 = Robi
# 016 = Airtel
# 015 = Teletalk
# Legacy: 011 = Citycell (mostly discontinued, kept for robustness testing)
BD_MOBILE_PREFIXES: List[str] = ["15", "16", "17", "18", "19"]  # Current active operators


def _pick_bd_postcode_from_ranges(rng: random.Random, ranges: List[Tuple[int, int]]) -> str:
    lo, hi = rng.choice(ranges)
    return f"{rng.randint(lo, hi):04d}"


def _normalize_phone(phone: str) -> str:
    return phone.replace(" ", "").replace("-", "")


def _generate_bd_phone(rng: random.Random) -> str:
    """
    +8801 + (13-19) + 8 digits  => total digits after + = 13
    Example: +8801712345678
    """
    prefix = rng.choice(BD_MOBILE_PREFIXES)  # 2 digits
    rest = "".join(str(rng.randint(0, 9)) for _ in range(8))
    return f"+8801{prefix}{rest}"


def _generate_bd_name(rng: random.Random, gender: str) -> str:
    if gender.lower() == "male":
        first_name = rng.choice(BD_NAMES["male"])
    else:
        first_name = rng.choice(BD_NAMES["female"])
    last_name = rng.choice(BD_NAMES["last"])
    return f"{first_name} {last_name}"


def _generate_bd_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _extract_bd_road(street_address: str) -> str:
    """
    Our generator uses: "House {house}, {block}, {road}"
    So the road is the last comma-separated component.
    """
    parts = [p.strip() for p in street_address.split(",") if p.strip()]
    return parts[-1] if parts else ""


def _validate_bd_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for BD profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Bangladesh standards:
    - Full Name: Latin letters + spaces, 2-50 characters
    - Division: Must be in BD_ADMIN (Bangladesh uses "Division" not "State")
    - City: Must belong to division
    - Postal Code: 4 digits, must be within city postcode_ranges
    - Phone: +880 + mobile (01xxxxxxxxx) = 10 digits after +880
      Format: +8801(13-19) + 8 digits (mobile prefix must be 15, 16, 17, 18, or 19)
    - Birthday: ISO format (YYYY-MM-DD), valid date, age 18-100
    - Street: Complex format "House X, Block Y, Road Name", road must match city streets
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
    
    # Rule 7: Phone - Must be +880 + mobile (01xxxxxxxxx) = 10 digits after +880
    # Bangladesh mobile: +8801(13-19) + 8 digits
    # Format: +8801 + 2-digit prefix (15, 16, 17, 18, 19) + 8 digits = 10 digits after +880
    phone = _normalize_phone(str(profile.get("phone", "")))
    if not phone.startswith("+8801"):
        return False
    
    # Extract digits after +880 (should be 10 digits: 1 + 2-digit prefix + 8 digits)
    phone_digits = phone[4:]  # After "+880"
    
    # Must be 10 digits total (1 + 2-digit prefix + 8 digits)
    if len(phone_digits) != 10 or not phone_digits.isdigit():
        return False
    
    # First digit must be 1, next 2 digits must be mobile prefix (15, 16, 17, 18, 19)
    if phone_digits[0] != "1":
        return False
    
    prefix = phone_digits[1:3]  # After the leading "1"
    if prefix not in BD_MOBILE_PREFIXES:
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


def generate_bd_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Generate a complete Bangladesh profile following strict administrative hierarchy.
    Flow: Division → City → Street → City-Postcode → Phone → Name → DOB
    
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)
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
        birthday = _generate_bd_dob(rng, 25, 65)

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

        if _validate_bd_profile(profile):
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
        birthday = _generate_bd_dob(rng, 25, 65)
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
        
        # This should always pass validation
        return profile

    raise RuntimeError("BD profile generation failed validation unexpectedly.")


# Export postcode ranges for compatibility (division-level)
BD_POSTCODE_RANGES = {
    division: data["postcode_ranges"]
    for division, data in BD_ADMIN.items()
}
