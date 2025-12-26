"""
Sweden (SE) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing counties/cities/streets)
- City/Street -> exact postnummer (no +/- variation)
- Exact street match (no substring)
- Deterministic via seed (same seed => same output)
"""
import random
from typing import Dict, Any, Optional
from datetime import date

from .base import get_country_name


# Sweden administrative hierarchy (Län -> Stad -> Streets with specific postal codes)
# Sweden postal codes: 5 digits (123 45 format, but stored as 12345)
SE_ADMIN: Dict[str, Dict[str, Any]] = {
    "Stockholm": {
        "postcode_ranges": [(10000, 19999)],
        "cities": {
            "Stockholm": {
                "Drottninggatan": 11151,
                "Kungsgatan": 11143,
                "Birger Jarlsgatan": 11145,
                "Strandvägen": 11456,
            },
        },
    },
    "Västra Götaland": {
        "postcode_ranges": [(40000, 49999)],
        "cities": {
            "Göteborg": {
                "Avenyn": 41136,
                "Kungsgatan": 41119,
                "Vasagatan": 41137,
            },
        },
    },
    "Skåne": {
        "postcode_ranges": [(20000, 29999)],
        "cities": {
            "Malmö": {
                "Stortorget": 21122,
                "Södergatan": 21134,
                "Lilla Torg": 21134,
            },
        },
    },
    "Uppsala": {
        "postcode_ranges": [(75000, 75999)],
        "cities": {
            "Uppsala": {
                "Svartbäcksgatan": 75332,
                "Kungsängsgatan": 75322,
            },
        },
    },
}

# Swedish names dataset
SE_NAMES = {
    "male": [
        "Erik", "Lars", "Karl", "Anders", "Per", "Johan", "Nils", "Jan",
        "Hans", "Olof", "Mikael", "Daniel", "Fredrik", "Peter", "Magnus",
        "Stefan", "Thomas", "Marcus", "Mattias", "Alexander",
    ],
    "female": [
        "Anna", "Eva", "Maria", "Karin", "Kristina", "Lena", "Sara", "Emma",
        "Malin", "Ingrid", "Elisabeth", "Linda", "Helena", "Birgitta", "Susanne",
        "Cecilia", "Ulrika", "Jenny", "Johanna", "Sofia",
    ],
    "last": [
        "Andersson", "Johansson", "Karlsson", "Nilsson", "Eriksson", "Larsson",
        "Olsson", "Persson", "Svensson", "Gustafsson", "Pettersson", "Jonsson",
        "Jansson", "Hansson", "Bengtsson", "Jönsson", "Lindberg", "Jakobsson",
        "Magnusson", "Olofsson",
    ],
}

# Sweden mobile phone prefixes (after +46): typically 9 digits starting with 7
# Common mobile prefixes: 70, 72, 73, 76 (2-digit after +46)
SE_MOBILE_PREFIXES = ["70", "72", "73", "76", "79"]  # Most common mobile prefixes
SE_MOBILE_PREFIX = "7"  # Legacy: single digit prefix


def _generate_se_postcode(rng: random.Random, base: int) -> str:
    """Generate Swedish postal code: 5 digits (formatted as 123 45 but stored as 12345)"""
    return f"{base:05d}"


def _generate_se_phone(rng: random.Random) -> str:
    """Generate Sweden phone number: +46 + 9 digits (mobile starts with 7)"""
    mobile_digit = SE_MOBILE_PREFIX
    rest = "".join(str(rng.randint(0, 9)) for _ in range(8))
    return f"+46{mobile_digit}{rest}"


def _generate_se_name(rng: random.Random, gender: str) -> str:
    first = rng.choice(SE_NAMES["male"] if gender == "male" else SE_NAMES["female"])
    last = rng.choice(SE_NAMES["last"])
    return f"{first} {last}"


def _generate_se_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _validate_se_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for SE profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Sweden standards:
    - Full Name: Latin + Nordic characters (å, ä, ö, Å, Ä, Ö), 2-50 chars
    - County: Must be in SE_ADMIN (Sweden uses "län" not "state")
    - City: Must belong to county, may contain Nordic characters
    - Postal Code: 5 digits (XXX XX format, stored as XXXXX)
    - Phone: +46 + 9 digits, mobile typically starts with 70, 72, 73, 76
    - Birthday: ISO format (YYYY-MM-DD), valid date, age 18-100
    - Street: Street name + house number format
    """
    import re
    from datetime import datetime, date
    
    # Rule 1: Full Name - Latin + Nordic characters, 2-50 characters
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 50:
        return False
    
    # Regex: Latin alphabet + Nordic characters (å, ä, ö, Å, Ä, Ö) + spaces
    if not re.match(r'^[A-Za-zÅÄÖåäö\s]{2,50}$', full_name):
        return False
    
    # Rule 2: Name must match gender
    gender = str(profile.get("gender", "")).lower().strip()
    if gender not in {"male", "female"}:
        return False
    
    name_parts = full_name.split()
    if len(name_parts) < 2:
        return False
    
    first = name_parts[0]
    if gender == "male" and first not in SE_NAMES["male"]:
        return False
    if gender == "female" and first not in SE_NAMES["female"]:
        return False
    
    # Rule 3: County (län) exists - Sweden uses "County" not "State"
    county = str(profile.get("state_or_region", "")).strip()
    if county not in SE_ADMIN:
        return False
    
    # Rule 4: City exists in county
    city = str(profile.get("city", "")).strip()
    if city not in SE_ADMIN[county]["cities"]:
        return False
    
    # Rule 5: Postal Code - Must be 5 digits (accept both 41137 and 411 37 formats)
    postcode = str(profile.get("postal_code", "")).strip()
    # Remove space if present (normalize XXX XX to XXXXX)
    postcode_normalized = postcode.replace(" ", "")
    
    if len(postcode_normalized) != 5 or not postcode_normalized.isdigit():
        return False
    
    postcode_int = int(postcode_normalized)
    
    # Rule 6: Street exact match
    street_address = str(profile.get("street_address", "")).strip()
    parts = street_address.split()
    if len(parts) < 2:
        return False
    
    # Extract street name (everything except last part which should be house number)
    street_name = " ".join(parts[:-1])
    
    city_data = SE_ADMIN[county]["cities"][city]
    if street_name not in city_data:
        return False
    
    # Rule 7: Postal code must match street
    expected_postcode = city_data[street_name]
    if postcode_int != expected_postcode:
        return False
    
    # Rule 8: Phone - Must be +46 + 9 digits
    phone = str(profile.get("phone", "")).strip()
    if not phone.startswith("+46"):
        return False
    
    # Extract digits after +46
    phone_digits = phone[3:].replace(" ", "").replace("-", "")
    if len(phone_digits) != 9 or not phone_digits.isdigit():
        return False
    
    # Mobile typically starts with 70, 72, 73, 76, 79 (2-digit prefix)
    # But also accept single digit 7 for backward compatibility
    if phone_digits[0] != SE_MOBILE_PREFIX:
        return False
    
    # Prefer validation with 2-digit prefix if available
    if len(phone_digits) >= 2:
        two_digit_prefix = phone_digits[:2]
        # Accept if it's a known mobile prefix (70, 72, 73, 76, 79)
        # Or if it starts with 7 but not in known prefixes (legacy/other mobile)
        if two_digit_prefix not in SE_MOBILE_PREFIXES:
            # Still accept if first digit is 7 (other mobile prefixes)
            if phone_digits[0] != "7":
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


def generate_se_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    county = rng.choice(list(SE_ADMIN.keys()))
    county_data = SE_ADMIN[county]

    city = rng.choice(list(county_data["cities"].keys()))
    city_data = county_data["cities"][city]

    street_name = rng.choice(list(city_data.keys()))
    postcode = _generate_se_postcode(rng, city_data[street_name])

    gender = rng.choice(["male", "female"])
    full_name = _generate_se_name(rng, gender)

    phone = _generate_se_phone(rng)
    birthday = _generate_se_dob(rng, 25, 65)

    street_number = rng.randint(1, 200)
    street_address = f"{street_name} {street_number}"

    profile = {
        "country_iso_code": "SE",
        "country_name": get_country_name("SE"),
        "full_name": full_name,
        "city": city,
        "state_or_region": county,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postcode,
    }

    if not _validate_se_profile(profile):
        raise RuntimeError("SE profile generation failed validation unexpectedly.")

    return profile


# Export postal code ranges for compatibility
SE_POSTCODE_RANGES = {
    county: data["postcode_ranges"]
    for county, data in SE_ADMIN.items()
}

