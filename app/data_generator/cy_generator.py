"""
Cyprus (CY) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing districts/cities/streets)
- City/Street -> exact postcode (no +/- variation)
- Exact street match (no substring)
- Deterministic via seed (same seed => same output)
"""
from typing import Dict, Any, Optional
import random
from datetime import date

from .base import get_country_name

# Cyprus administrative hierarchy (District -> City -> Streets with specific postcodes)
# Cyprus postcodes: 4 digits
CY_ADMIN: Dict[str, Dict[str, Any]] = {
    "Nicosia": {
        "postcode_ranges": [(1000, 1999)],
        "cities": {
            "Nicosia": {
                "Makarios Avenue": 1065,
                "Ledra Street": 1011,
                "Stasikratous Street": 1060,
                "Archbishop Makarios III Avenue": 1065,
            },
            "Strovolos": {
                "Strovolos Avenue": 2010,
                "Athalassa Avenue": 2015,
            },
        },
    },
    "Limassol": {
        "postcode_ranges": [(3000, 3999)],
        "cities": {
            "Limassol": {
                "Makarios Avenue": 3040,
                "Amathus Avenue": 3105,
                "Gladstone Street": 3042,
                "Spyrou Araouzou Street": 3041,
            },
        },
    },
    "Larnaca": {
        "postcode_ranges": [(6000, 6999)],
        "cities": {
            "Larnaca": {
                "Athenon Avenue": 6021,
                "Piale Pascha": 6020,
                "Zinonos Kitieos Street": 6022,
            },
        },
    },
    "Paphos": {
        "postcode_ranges": [(8000, 8999)],
        "cities": {
            "Paphos": {
                "Tombs of the Kings Avenue": 8041,
                "Apostolou Pavlou Avenue": 8042,
                "Makarios Avenue": 8040,
            },
        },
    },
    "Famagusta": {
        "postcode_ranges": [(5000, 5999)],
        "cities": {
            "Paralimni": {
                "1st April Street": 5280,
                "Agia Napa Avenue": 5281,
            },
        },
    },
    "Kyrenia": {
        "postcode_ranges": [(9000, 9999)],
        "cities": {
            "Kyrenia": {
                "Karaoğlanoğlu Street": 9930,
                "Atatürk Avenue": 9931,
            },
        },
    },
}

CY_NAMES = {
    "male": [
        "Andreas", "Christos", "Dimitris", "George", "Ioannis", "Kyriakos", "Michalis",
        "Nikos", "Panagiotis", "Petros", "Stavros", "Yiannis", "Alexandros", "Constantinos",
        "Michael", "David", "John", "Robert", "James",
    ],
    "female": [
        "Maria", "Elena", "Sophia", "Anna", "Christina", "Ioanna", "Katerina",
        "Maria", "Natalia", "Stella", "Theodora", "Andriana", "Eleni", "Georgia",
        "Emily", "Emma", "Sarah", "Olivia", "Isabella",
    ],
    "last": [
        "Andreou", "Christou", "Demetriou", "Georgiou", "Ioannou", "Kyriakou", "Michael",
        "Nicolaou", "Panayiotou", "Petrou", "Stavrou", "Yianni", "Alexandrou", "Constantinou",
        "Smith", "Johnson", "Williams", "Brown", "Jones",
    ],
}

# Cyprus phone format: +357 + 8 digits
# Landlines: district dial codes (government-controlled areas)
CY_LANDLINE_PREFIX_BY_DISTRICT = {
    "Nicosia": "22",
    "Famagusta": "23",
    "Larnaca": "24",
    "Limassol": "25",
    "Paphos": "26",
}
# Mobiles commonly use these 2-digit prefixes (8 digits total after +357)
CY_MOBILE_PREFIXES_2D = ["94", "95", "96", "97", "99"]

# Determinism anchor date for seeded runs
CY_DETERMINISM_ANCHOR_TODAY = date(2026, 1, 1)


def _recompute_district_ranges(district_data: Dict[str, Any]) -> None:
    """Recompute postcode ranges from actual street postcodes in the district."""
    codes = []
    for city_data in district_data["cities"].values():
        for pc in city_data.values():
            codes.append(int(pc))
    district_data["postcode_ranges"] = [(min(codes), max(codes))] if codes else [(0, 0)]


# Recompute postcode ranges from actual data
for _d, _dd in CY_ADMIN.items():
    _recompute_district_ranges(_dd)


def _generate_cy_name(rng: random.Random, gender: str, synthetic_mode: bool = True) -> str:
    """Generate Cypriot name from dataset."""
    given = rng.choice(CY_NAMES["male"] if gender.lower() == "male" else CY_NAMES["female"])
    last = rng.choice(CY_NAMES["last"])
    return f"{given} {last}"


def _generate_cy_phone(
    rng: random.Random,
    district: str,
    synthetic_mode: bool = True,
    prefer_landline: bool = True,
) -> str:
    """
    Cyprus phone: +357 + 8 digits
    Landline: 22/23/24/25/26 + 6 digits
    Mobile: 94/95/96/97/99 + 6 digits
    """
    can_landline = district in CY_LANDLINE_PREFIX_BY_DISTRICT

    use_landline = prefer_landline and can_landline
    if not use_landline:
        prefix = rng.choice(CY_MOBILE_PREFIXES_2D)
    else:
        prefix = CY_LANDLINE_PREFIX_BY_DISTRICT[district]

    if synthetic_mode:
        rest = "123456"  # 6 digits; avoids invalid "+35712345678"
    else:
        rest = "".join(str(rng.randint(0, 9)) for _ in range(6))

    return f"+357{prefix}{rest}"


def _generate_cy_dob(rng: random.Random, today: date, min_age: int = 25, max_age: int = 65) -> str:
    """Generate date of birth in YYYY-MM-DD format."""
    birth_year = today.year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _postcode_in_district_range(district_data: Dict[str, Any], postcode: int) -> bool:
    """Check if postcode is within district's postcode ranges."""
    for lo, hi in district_data["postcode_ranges"]:
        if lo <= postcode <= hi:
            return True
    return False


def _validate_cy_profile(profile: Dict[str, Any], today: Optional[date] = None) -> bool:
    """
    Auto-reject rules for CY profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Cyprus standards:
    - Full Name: Latin letters + spaces, 2-50 characters
    - District: Must be in CY_ADMIN (Cyprus uses "District")
    - City: Must belong to district
    - Postal Code: 4 digits, must match exact street mapping AND within district postcode_ranges
    - Phone: +357 + 8 digits
    - Birthday: ISO format (YYYY-MM-DD), valid date, age 18-100
    - Street: Exact street name match (last comma-separated component)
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
    
    # Check name parts
    parts = full_name.split()
    if len(parts) < 2:
        return False
    
    last = parts[-1]
    given = " ".join(parts[:-1])
    
    if last not in CY_NAMES["last"]:
        return False
    if gender == "male" and given not in CY_NAMES["male"]:
        return False
    if gender == "female" and given not in CY_NAMES["female"]:
        return False
    
    # Rule 3: District exists - Cyprus uses "District"
    district = str(profile.get("state_or_region", "")).strip()
    if district not in CY_ADMIN:
        return False
    
    # Rule 4: City exists in district
    city = str(profile.get("city", "")).strip()
    if city not in CY_ADMIN[district]["cities"]:
        return False
    
    city_data = CY_ADMIN[district]["cities"][city]
    
    # Rule 5: Street - Exact match (last comma-separated component)
    street = str(profile.get("street_address", "")).strip()
    if not street:
        return False
    
    # Ensure street address has comma separator (format: "{unit}, {street_name}")
    if "," not in street:
        return False
    
    # Exact street name is the last comma-separated component
    street_name = street.split(",")[-1].strip()
    
    if street_name not in city_data:
        return False
    
    # Rule 6: Postal Code - Must be 4 digits, match exact street mapping, AND within district range
    postcode_str = str(profile.get("postal_code", "")).strip()
    if len(postcode_str) != 4 or not postcode_str.isdigit():
        return False
    postcode = int(postcode_str)
    
    # Postal Code must match exact street mapping
    expected = int(city_data[street_name])
    if postcode != expected:
        return False
    
    # Optional: keep range check as an extra invariant
    if not _postcode_in_district_range(CY_ADMIN[district], postcode):
        return False
    
    # Rule 7: Phone - Must be +357 + 8 digits, valid prefix
    phone = str(profile.get("phone", "")).strip()
    if not phone.startswith("+357"):
        return False
    
    phone_digits = phone[4:].replace(" ", "").replace("-", "")
    if len(phone_digits) != 8 or not phone_digits.isdigit():
        return False
    
    prefix2 = phone_digits[:2]
    
    # Allow mobiles
    if prefix2 in CY_MOBILE_PREFIXES_2D:
        pass
    # Allow landlines if district is one of the mapped ones
    elif district in CY_LANDLINE_PREFIX_BY_DISTRICT and prefix2 == CY_LANDLINE_PREFIX_BY_DISTRICT[district]:
        pass
    else:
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


def generate_cy_profile(seed: Optional[int] = None, synthetic_mode: bool = True, today: Optional[date] = None) -> Dict[str, Any]:
    """
    Generate a complete Cyprus profile following strict administrative hierarchy.
    Flow: District → City → Street → Postcode → Phone → Name → DOB
    
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)
    
    if today is None:
        today = CY_DETERMINISM_ANCHOR_TODAY if seed is not None else date.today()

    district = rng.choice(list(CY_ADMIN.keys()))
    district_data = CY_ADMIN[district]
    city = rng.choice(list(district_data["cities"].keys()))
    city_data = district_data["cities"][city]
    
    street_name = rng.choice(list(city_data.keys()))
    postcode = f"{city_data[street_name]:04d}"

    gender = rng.choice(["male", "female"])
    full_name = _generate_cy_name(rng, gender, synthetic_mode=synthetic_mode)

    phone = _generate_cy_phone(rng, district=district, synthetic_mode=synthetic_mode)
    birthday = _generate_cy_dob(rng, today, 25, 65)

    if synthetic_mode:
        unit = f"No. {rng.randint(1, 99)}, Test Area"
    else:
        unit = f"{rng.randint(1, 999)}"
    
    street_address = f"{unit}, {street_name}"

    profile = {
        "country_iso_code": "CY",
        "country_name": get_country_name("CY"),
        "full_name": full_name,
        "city": city,
        "state_or_region": district,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postcode,
    }

    if not _validate_cy_profile(profile, today=today):
        raise RuntimeError("CY profile generation failed validation unexpectedly.")

    return profile


# Export postcode ranges for compatibility
CY_POSTCODE_RANGES = {
    district: data["postcode_ranges"]
    for district, data in CY_ADMIN.items()
}

