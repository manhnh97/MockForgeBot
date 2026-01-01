"""
Malaysia (MY) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing states/cities/streets)
- City/Street -> exact postcode (no +/- variation)
- Exact street match (no substring)
- Deterministic via seed (same seed => same output)
"""
from typing import Dict, Any, Optional
import random
from datetime import date

from .base import get_country_name

# Malaysia administrative hierarchy (State -> City -> Streets with specific postcodes)
# Malaysia postcodes: 5 digits
MY_ADMIN: Dict[str, Dict[str, Any]] = {
    "Selangor": {
        "postcode_ranges": [(40000, 49999)],
        "cities": {
            "Petaling Jaya": {
                "Jalan Utara": 46200,
                "Jalan Barat": 46000,
                "Jalan Selatan": 46300,
            },
            "Shah Alam": {
                "Persiaran Perbandaran": 40000,
                "Jalan Perbandaran": 40000,
            },
        },
    },
    "Wilayah Persekutuan Kuala Lumpur": {
        "postcode_ranges": [(50000, 59999)],
        "cities": {
            "Kuala Lumpur": {
                "Jalan Bukit Bintang": 50000,
                "Jalan Ampang": 50450,
                "Jalan Tun Razak": 50400,
                "Jalan Sultan Ismail": 50250,
            },
        },
    },
    "Johor": {
        "postcode_ranges": [(80000, 89999)],
        "cities": {
            "Johor Bahru": {
                "Jalan Wong Ah Fook": 80000,
                "Jalan Trus": 80000,
                "Jalan Ibrahim": 80000,
            },
            "Pasir Gudang": {
                "Jalan Perindustrian": 81700,
            },
        },
    },
    "Penang": {
        "postcode_ranges": [(10000, 14999)],
        "cities": {
            "George Town": {
                "Jalan Penang": 10000,
                "Jalan Chulia": 10200,
                "Jalan Masjid": 10100,
            },
            "Butterworth": {
                "Jalan Bagan": 12000,
            },
        },
    },
    "Sabah": {
        "postcode_ranges": [(88000, 89999)],
        "cities": {
            "Kota Kinabalu": {
                "Jalan Gaya": 88000,
                "Jalan Tun Fuad": 88400,
            },
        },
    },
}

MY_NAMES = {
    "male": [
        "Ahmad", "Muhammad", "Mohd", "Abdul", "Azman", "Hassan", "Ibrahim",
        "Ismail", "Razak", "Zainal", "Faizal", "Hakim", "Rashid", "Salleh",
        "Daniel", "David", "James", "John", "Michael", "Robert",
    ],
    "female": [
        "Aminah", "Fatimah", "Siti", "Nor", "Zainab", "Mariam", "Sarah",
        "Aisyah", "Khadijah", "Nur", "Nurul", "Salmah", "Rashidah", "Zuraidah",
        "Emily", "Emma", "Sarah", "Sophia", "Olivia", "Isabella",
    ],
    "last": [
        "Abdullah", "Ahmad", "Ali", "Hassan", "Ibrahim", "Ismail", "Mohamed",
        "Rahman", "Rashid", "Salleh", "Tan", "Lee", "Lim", "Wong", "Chin",
        "Ong", "Teh", "Goh", "Ng", "Cheong",
    ],
}

# Malaysia mobile codes (2-digit after +60)
# Valid mobile codes: 10, 11, 12, 13, 14, 16, 17, 18, 19
# Note: 13 is valid but 1300 is hotline/service number (not mobile)
MY_MOBILE_CODES = {"10", "11", "12", "13", "14", "16", "17", "18", "19"}
# Hotline/service numbers to reject (for OTP/SMS purposes)
MY_HOTLINE_PREFIXES = ["1300", "1800", "1900"]  # Service numbers, not mobile

# Determinism anchor date for seeded runs
MY_DETERMINISM_ANCHOR_TODAY = date(2026, 1, 1)


def _generate_my_name(rng: random.Random, gender: str, synthetic_mode: bool = True) -> str:
    """Generate Malaysian name from dataset."""
    given = rng.choice(MY_NAMES["male"] if gender.lower() == "male" else MY_NAMES["female"])
    last = rng.choice(MY_NAMES["last"])
    return f"{given} {last}"


def _generate_my_phone(rng: random.Random, synthetic_mode: bool = True) -> str:
    """Generate Malaysia phone number: +60 + mobile code (2 digits) + subscriber (7 or 8 digits)."""
    while True:
        code = rng.choice(sorted(MY_MOBILE_CODES))  # 10,11,12...
        subscriber_len = 8 if code == "11" else 7

        if synthetic_mode:
            # Recognizable but never triggers 1300/1800/1900
            subscriber = "12345678" if subscriber_len == 8 else "1234567"
        else:
            subscriber = "".join(str(rng.randint(0, 9)) for _ in range(subscriber_len))

        digits = f"{code}{subscriber}"  # digits after +60

        if any(digits.startswith(p) for p in MY_HOTLINE_PREFIXES):
            # only possible in random mode (or if you change synthetic pattern)
            continue

        return f"+60{digits}"


def _generate_my_dob(rng: random.Random, today: date, min_age: int = 25, max_age: int = 65) -> str:
    """Generate date of birth in YYYY-MM-DD format."""
    birth_year = today.year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _postcode_in_state_range(state_data: Dict[str, Any], postcode: int) -> bool:
    """Check if postcode is within state's postcode ranges."""
    for lo, hi in state_data["postcode_ranges"]:
        if lo <= postcode <= hi:
            return True
    return False


def _validate_my_profile(profile: Dict[str, Any], today: Optional[date] = None) -> bool:
    """
    Auto-reject rules for MY profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Malaysia standards:
    - Full Name: Latin letters + spaces, 2-50 characters
    - State: Must be in MY_ADMIN (Malaysia uses "State")
    - City: Must belong to state
    - Postal Code: 5 digits, must match exact street mapping AND within state postcode_ranges
    - Phone: +60 + mobile code (01x) + subscriber, rejects hotline/service numbers
    - Birthday: ISO format (YYYY-MM-DD), valid date, age 18-100
    - Street: Exact street name match (last comma-separated component)
    
    NOTE: This generator creates synthetic data (Taman Ujian, synthetic phone patterns).
    For production use, consider adding validation to detect and reject synthetic patterns:
    - Names containing QA, DUMMY
    - Cities/streets containing Ujian, Test, Fake
    - Postal codes like 00000, 12345
    - Hotline/service numbers (1300, 1800, 1900) - already rejected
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
    
    if last not in MY_NAMES["last"]:
        return False
    if gender == "male" and given not in MY_NAMES["male"]:
        return False
    if gender == "female" and given not in MY_NAMES["female"]:
        return False
    
    # Rule 3: State exists - Malaysia uses "State"
    state = str(profile.get("state_or_region", "")).strip()
    if state not in MY_ADMIN:
        return False
    
    # Rule 4: City exists in state
    city = str(profile.get("city", "")).strip()
    if city not in MY_ADMIN[state]["cities"]:
        return False
    
    city_data = MY_ADMIN[state]["cities"][city]
    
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
    
    # Rule 6: Postal Code - Must be 5 digits, match exact street mapping, AND within state range
    postcode_str = str(profile.get("postal_code", "")).strip()
    if len(postcode_str) != 5 or not postcode_str.isdigit():
        return False
    postcode = int(postcode_str)
    
    # Postal Code must match exact street mapping
    expected = int(city_data[street_name])
    if postcode != expected:
        return False
    
    # Optional: keep range check as an extra invariant
    if not _postcode_in_state_range(MY_ADMIN[state], postcode):
        return False
    
    # Rule 7: Phone - Must be +60 + mobile code (01x) + subscriber
    phone = str(profile.get("phone", "")).strip()
    if not phone.startswith("+60"):
        return False
    
    # Extract digits after +60
    phone_digits = phone[3:].replace(" ", "").replace("-", "")
    if not phone_digits.isdigit():
        return False
    
    # Reject hotline/service numbers (1300, 1800, 1900) - not suitable for OTP/SMS
    for hotline_prefix in MY_HOTLINE_PREFIXES:
        if phone_digits.startswith(hotline_prefix):
            return False
    
    # Validate length: 9 or 10 digits total
    if len(phone_digits) not in (9, 10):
        return False
    
    # Extract mobile code (2 digits)
    code = phone_digits[:2]
    if code not in MY_MOBILE_CODES:
        return False
    
    # Code 11 requires 10 digits total, others require 9 digits
    if code == "11" and len(phone_digits) != 10:
        return False
    if code != "11" and len(phone_digits) != 9:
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


def generate_my_profile(seed: Optional[int] = None, synthetic_mode: bool = True, today: Optional[date] = None) -> Dict[str, Any]:
    """
    Generate a complete Malaysia profile following strict administrative hierarchy.
    Flow: State → City → Street → Postcode → Phone → Name → DOB
    
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)
    
    if today is None:
        today = MY_DETERMINISM_ANCHOR_TODAY if seed is not None else date.today()

    state = rng.choice(list(MY_ADMIN.keys()))
    state_data = MY_ADMIN[state]
    city = rng.choice(list(state_data["cities"].keys()))
    city_data = state_data["cities"][city]
    
    street_name = rng.choice(list(city_data.keys()))
    postcode = f"{city_data[street_name]:05d}"

    gender = rng.choice(["male", "female"])
    full_name = _generate_my_name(rng, gender, synthetic_mode=synthetic_mode)

    phone = _generate_my_phone(rng, synthetic_mode=synthetic_mode)
    birthday = _generate_my_dob(rng, today, 25, 65)

    if synthetic_mode:
        unit = f"No. {rng.randint(1, 99)}, Taman Ujian"
    else:
        taman = rng.choice(["Taman", "Bandar", "Desa", "Kampung", "Sri"])
        taman_name = rng.choice(["Maju", "Indah", "Damai", "Sejahtera", "Bestari", "Harmoni", "Permai"])
        unit = f"No. {rng.randint(1, 99)}, {taman} {taman_name}"

    street_address = f"{unit}, {street_name}"

    profile = {
        "country_iso_code": "MY",
        "country_name": get_country_name("MY"),
        "full_name": full_name,
        "city": city,
        "state_or_region": state,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postcode,
    }

    if not _validate_my_profile(profile, today=today):
        raise RuntimeError("MY profile generation failed validation unexpectedly.")

    return profile


# Export postcode ranges for compatibility
MY_POSTCODE_RANGES = {
    state: data["postcode_ranges"]
    for state, data in MY_ADMIN.items()
}
