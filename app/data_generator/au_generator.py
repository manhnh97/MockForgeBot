"""
Australia (AU) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing states/cities/streets)
- City/Street -> exact postcode (no +/- variation)
- Exact street match (no substring)
- Deterministic via seed (same seed => same output)
"""
import random
from typing import Dict, Any, List, Tuple, Optional
from datetime import date

from .base import get_country_name

# Australia administrative hierarchy (State -> City -> Streets + Postcode Ranges)
# CRITICAL:
# - Streets must belong to city
# - City must belong to state
# - Postcode must belong to city (NOT just state)
# - AU postcodes are 4 digits (leading zeros allowed, e.g. NT: 0800)
AU_ADMIN: Dict[str, Dict[str, Any]] = {
    "NSW": {
        "postcode_ranges": [(2000, 2599), (2620, 2899)],
        "cities": {
            "Sydney": {
                "postcode_ranges": [(2000, 2020)],
                "streets": [
                    "George St", "Pitt St", "Oxford St", "Parramatta Rd",
                    "King St", "Castlereagh St", "Elizabeth St", "Macquarie St"
                ],
            },
            "Newcastle": {
                "postcode_ranges": [(2300, 2308)],
                "streets": ["Hunter St", "King St", "Darby St", "Beaumont St"],
            },
            "Wollongong": {
                "postcode_ranges": [(2500, 2522)],
                "streets": ["Crown St", "Princes Hwy", "Keira St", "Market St"],
            },
            "Parramatta": {
                "postcode_ranges": [(2150, 2151)],
                "streets": ["Church St", "George St", "Macquarie St", "Great Western Hwy"],
            },
        },
    },
    "VIC": {
        "postcode_ranges": [(3000, 3999)],
        "cities": {
            "Melbourne": {
                "postcode_ranges": [(3000, 3008)],
                "streets": [
                    "Collins St", "Swanston St", "Flinders St", "Bourke St",
                    "Elizabeth St", "La Trobe St", "Lonsdale St", "Spring St"
                ],
            },
            "Geelong": {
                "postcode_ranges": [(3220, 3221)],
                "streets": ["Moorabool St", "High St", "Ryrie St", "Pakington St"],
            },
            "Ballarat": {
                "postcode_ranges": [(3350, 3356)],
                "streets": ["Sturt St", "Lydiard St", "Dana St"],
            },
        },
    },
    "QLD": {
        "postcode_ranges": [(4000, 4999)],
        "cities": {
            "Brisbane": {
                "postcode_ranges": [(4000, 4006)],
                "streets": [
                    "Queen St", "Adelaide St", "Logan Rd", "Wickham Terrace",
                    "Edward St", "George St", "Ann St", "Fortitude Valley"
                ],
            },
            "Gold Coast": {
                "postcode_ranges": [(4217, 4220)],
                "streets": ["Gold Coast Hwy", "Olsen Ave", "Surfers Paradise Blvd", "Cavill Ave"],
            },
            "Cairns": {
                "postcode_ranges": [(4870, 4870)],
                "streets": ["Shields St", "Lake St", "Abbott St"],
            },
        },
    },
    "WA": {
        "postcode_ranges": [(6000, 6999)],
        "cities": {
            "Perth": {
                "postcode_ranges": [(6000, 6005)],
                "streets": [
                    "St Georges Terrace", "Hay St", "Albany Hwy", "Murray St",
                    "Wellington St", "Roe St", "Beaufort St"
                ],
            },
            "Fremantle": {
                "postcode_ranges": [(6160, 6160)],
                "streets": ["High St", "South Terrace", "Cantonment St"],
            },
        },
    },
    "SA": {
        "postcode_ranges": [(5000, 5799)],
        "cities": {
            "Adelaide": {
                "postcode_ranges": [(5000, 5006)],
                "streets": [
                    "King William St", "Rundle Mall", "North Tce", "Grenfell St",
                    "Currie St", "Waymouth St", "Hindley St"
                ],
            },
            "Mount Gambier": {
                "postcode_ranges": [(5290, 5290)],
                "streets": ["Commercial St", "Bay Rd"],
            },
        },
    },
    "TAS": {
        "postcode_ranges": [(7000, 7999)],
        "cities": {
            "Hobart": {
                "postcode_ranges": [(7000, 7018)],
                "streets": ["Elizabeth St", "Macquarie St", "Salamanca Pl", "Davey St"],
            },
            "Launceston": {
                "postcode_ranges": [(7248, 7250)],
                "streets": ["George St", "Brisbane St", "Charles St"],
            },
        },
    },
    "NT": {
        "postcode_ranges": [(800, 899)],  # kept for compatibility export
        "cities": {
            "Darwin": {
                "postcode_ranges": [(800, 820)],  # 0800–0820
                "streets": ["Mitchell St", "Smith St", "Cavenagh St", "Stuart Hwy"],
            },
        },
    },
    "ACT": {
        "postcode_ranges": [(2600, 2619)],  # removed 0200-range for address validation
        "cities": {
            "Canberra": {
                "postcode_ranges": [(2600, 2617)],
                "streets": [
                    "Northbourne Ave", "London Circuit", "Commonwealth Ave",
                    "Constitution Ave", "Anzac Parade"
                ],
            },
        },
    },
}

# Australian names dataset
AU_NAMES = {
    "male": [
        "James", "Jack", "Liam", "Noah", "Oliver", "Ethan", "Thomas", "Henry",
        "William", "Lucas", "Mason", "Alexander", "Benjamin", "Daniel", "Matthew",
        "Samuel", "David", "Joseph", "Charlie", "Michael"
    ],
    "female": [
        "Charlotte", "Olivia", "Amelia", "Isla", "Mia", "Grace", "Sophie", "Ella",
        "Emily", "Ava", "Chloe", "Lily", "Zoe", "Ruby", "Emma", "Isabella",
        "Harper", "Lucy", "Matilda", "Hannah"
    ],
    "last": [
        "Smith", "Jones", "Williams", "Brown", "Taylor", "Wilson", "Johnson", "Martin",
        "Nguyen", "Lee", "Anderson", "White", "Harris", "Thompson", "Robinson",
        "Clark", "Lewis", "Walker", "Hall", "Young"
    ],
}

# AU mobile numbers after +61 begin with 4, typically 40–49
AU_MOBILE_PREFIXES: List[str] = ["40", "41", "42", "43", "44", "45", "47", "48", "49"]


def _pick_au_postcode_from_ranges(rng: random.Random, ranges: List[Tuple[int, int]]) -> str:
    lo, hi = rng.choice(ranges)
    postcode = rng.randint(lo, hi)
    return f"{postcode:04d}"


def _generate_au_phone(rng: random.Random) -> str:
    """
    Generate Australia mobile phone number:
    +61 4X XXXXXXXX (total digits after +61 = 9)
    """
    prefix = rng.choice(AU_MOBILE_PREFIXES)  # "4X"
    rest = "".join(str(rng.randint(0, 9)) for _ in range(7))
    return f"+61{prefix}{rest}"


def _generate_au_name(rng: random.Random, gender: str) -> str:
    if gender.lower() == "male":
        first_name = rng.choice(AU_NAMES["male"])
    else:
        first_name = rng.choice(AU_NAMES["female"])
    last_name = rng.choice(AU_NAMES["last"])
    return f"{first_name} {last_name}"


def _generate_au_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _extract_street_name(street_address: str) -> str:
    """
    Convert "96 Davey St" -> "Davey St"
    Assumes generator always uses "{number} {road}".
    """
    parts = street_address.strip().split()
    if len(parts) < 2:
        return ""
    return " ".join(parts[1:]).strip()


def _validate_au_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for AU profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Australia standards:
    - Full Name: Latin letters + spaces, 2-50 characters
    - State: Must be in AU_ADMIN (Australia uses state codes: NSW, VIC, QLD, WA, SA, TAS, NT, ACT)
    - City: Must belong to state
    - Postal Code: 4 digits, must be within city postcode_ranges (cross-field validation)
    - Phone: +61 + mobile (04...) = 9 digits after +61 (international format, no leading 0)
      Format: +614 + 2-digit prefix (40-49, excluding 46) + 7 digits
    - Birthday: ISO format (YYYY-MM-DD), valid date, age 18-100
    - Street: House number + street name format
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
        if first_name not in AU_NAMES["male"]:
            return False
    elif gender == "female":
        if first_name not in AU_NAMES["female"]:
            return False
    
    # Rule 3: State exists - Australia uses state codes (NSW, VIC, QLD, WA, SA, TAS, NT, ACT)
    # Also accepts full names but codes are standard
    state = str(profile.get("state_or_region", "")).strip()
    if state not in AU_ADMIN:
        return False
    
    state_data = AU_ADMIN[state]
    
    # Rule 4: City must belong to state
    city = str(profile.get("city", "")).strip()
    if city not in state_data["cities"]:
        return False
    
    city_data = state_data["cities"][city]
    
    # Rule 5: Postal Code - Must be 4 digits
    postcode = str(profile.get("postal_code", "")).strip()
    if len(postcode) != 4 or not postcode.isdigit():
        return False
    
    postcode_int = int(postcode)
    
    # Rule 6: Postcode must be within City range (strong geo constraint)
    if not any(lo <= postcode_int <= hi for lo, hi in city_data["postcode_ranges"]):
        return False
    
    # Rule 7: Phone - Must be +61 + mobile (04...) = 9 digits after +61
    # Australia mobile: domestic 04xx xxx xxx, international +614xxxxxxxx (no leading 0)
    phone = str(profile.get("phone", "")).strip()
    if not phone.startswith("+61"):
        return False
    
    # Extract digits after +61
    phone_digits = phone[3:].replace(" ", "").replace("-", "")
    
    # Must be 9 digits total (mobile 4xx xxxxxxx)
    if len(phone_digits) != 9 or not phone_digits.isdigit():
        return False
    
    # First digit must be 4 (mobile prefix)
    if phone_digits[0] != "4":
        return False
    
    # 2-digit prefix (after 4) must be in AU_MOBILE_PREFIXES (40-49, excluding 46)
    prefix = phone_digits[0:2]  # "4" + next digit
    if prefix not in AU_MOBILE_PREFIXES:
        return False
    
    # Rule 8: Street must match City streets exactly
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address:
        return False
    
    street_name = _extract_street_name(street_address)
    if not street_name:
        return False
    
    if street_name not in city_data["streets"]:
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


def generate_au_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    state = rng.choice(list(AU_ADMIN.keys()))
    state_data = AU_ADMIN[state]

    city = rng.choice(list(state_data["cities"].keys()))
    city_data = state_data["cities"][city]

    road = rng.choice(city_data["streets"])
    postcode = _pick_au_postcode_from_ranges(rng, city_data["postcode_ranges"])

    gender = rng.choice(["male", "female"])
    full_name = _generate_au_name(rng, gender)

    phone = _generate_au_phone(rng)
    birthday = _generate_au_dob(rng, 25, 65)

    street_number = rng.randint(1, 250)
    street_address = f"{street_number} {road}"

    profile = {
        "country_iso_code": "AU",
        "country_name": get_country_name("AU"),
        "full_name": full_name,
        "city": city,
        "state_or_region": state,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postcode,
    }

    if not _validate_au_profile(profile):
        raise RuntimeError("AU profile generation failed validation unexpectedly.")

    return profile


# Export STATE postcode ranges for compatibility (unchanged API)
AU_POSTCODE_RANGES = {state: data["postcode_ranges"] for state, data in AU_ADMIN.items()}
