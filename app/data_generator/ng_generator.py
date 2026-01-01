"""
Nigeria (NG) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing states/cities/streets)
- City/Street -> postal code (format-only validation, no hard cross-field check)
- Soft street validation (allows landmark-based address)
- Deterministic via seed (same seed => same output)

NOTE: Nigeria is "mobile-first & landmark-based" market:
- Phone rules are country-specific (+234, mobile prefixes, no leading 0 after +234)
- Address format is not standardized (landmark-based, house number optional)
- Name is very flexible (1-4 words, no middle/last name required)
- Postal code is optional and format-only (users rarely know exact ZIP)
- NIN (National ID) is important for KYC but should not hard-block signup
"""
import random
from typing import Dict, Any, Optional
from datetime import date, timedelta

from .base import get_country_name

# Determinism anchor for seeded runs
NG_DETERMINISM_ANCHOR_TODAY = date(2026, 1, 1)


# Nigeria administrative hierarchy (State/FCT -> City/LGA -> Streets with postal codes)
# Nigeria postal codes: 6 digits (format-only validation, not always accurate per street)
NG_ADMIN: Dict[str, Dict[str, Any]] = {
    "Lagos": {
        "postcode_ranges": [(100001, 102272)],
        "cities": {
            "Lagos": {
                "Adeola Odeku Street": 101241,
                "Victoria Island": 101241,
                "Ikeja": 100001,
                "Lekki": 105102,
            },
        },
    },
    "Abuja (FCT)": {
        "postcode_ranges": [(900001, 900288)],
        "cities": {
            "Abuja": {
                "Wuse 2": 900288,
                "Maitama": 900271,
                "Garki": 900241,
                "Asokoro": 900231,
            },
        },
    },
    "Rivers": {
        "postcode_ranges": [(500001, 500272)],
        "cities": {
            "Port Harcourt": {
                "GRA Phase 2": 500241,
                "Old GRA": 500241,
            },
        },
    },
    "Oyo": {
        "postcode_ranges": [(200001, 200272)],
        "cities": {
            "Ibadan": {
                "Bodija": 200231,
                "Agodi": 200241,
            },
        },
    },
    "Ogun": {
        "postcode_ranges": [(110001, 110272)],
        "cities": {
            "Abeokuta": {
                "Ibara": 110241,
            },
        },
    },
    "Kaduna": {
        "postcode_ranges": [(800001, 800272)],
        "cities": {
            "Kaduna": {
                "Ungwan Rimi": 800241,
            },
        },
    },
    "Kano": {
        "postcode_ranges": [(700001, 700272)],
        "cities": {
            "Kano": {
                "Nassarawa": 700241,
            },
        },
    },
    "Anambra": {
        "postcode_ranges": [(420001, 420272)],
        "cities": {
            "Awka": {
                "Ifite": 420241,
            },
        },
    },
    "Enugu": {
        "postcode_ranges": [(400001, 400272)],
        "cities": {
            "Enugu": {
                "Independence Layout": 400241,
            },
        },
    },
}

# Nigerian names dataset (very flexible: 1-4 words, English/local names)
NG_NAMES = {
    "male": [
        "Chukwuemeka", "Oluwaseun", "Adebayo", "Chinedu", "Emeka", "Oluwatobi", "Adeyemi", "Chukwudi", "Oluwafemi", "Adeolu",
        "Ikechukwu", "Oluwaseyi", "Adewale", "Chukwu", "Oluwadamilare", "Adeyinka", "Chidi", "Oluwasegun", "Adeyemi", "Chigozie",
        "John", "Michael", "David", "Robert", "William",
    ],
    "female": [
        "Chiamaka", "Oluwaseun", "Adebimpe", "Chinwe", "Ngozi", "Oluwatoyin", "Adeola", "Chinelo", "Oluwafunmilayo", "Adeyemi",
        "Ifeoma", "Oluwaseyi", "Adewunmi", "Chinaza", "Oluwadamilola", "Adeyinka", "Chidinma", "Oluwasegun", "Adeyemi", "Chiamaka",
        "Sarah", "Emily", "Sophia", "Emma", "Olivia",
    ],
    # Note: Last names are optional in Nigeria
    "last": [
        "Okafor", "Okoro", "Nwankwo", "Obi", "Eze", "Nwosu", "Onyeka", "Nwabueze", "Okonkwo", "Nwadike",
        "Adebayo", "Oluwaseun", "Adeyemi", "Adewale", "Adeyinka", "Adeolu", "Adeyemi", "Adewunmi", "Adeola", "Adebimpe",
    ],
}

# Nigeria mobile phone prefixes (after +234): MTN, Airtel, Glo, 9mobile
# Format: +234 + 3-digit mobile prefix + 7 digits = 10 digits after +234 (13 digits total, not counting '+')
# Mobile prefixes:
# MTN: 803, 806, 813, 814, 816, 903, 906
# Airtel: 701, 708, 802, 808
# Glo: 805, 807, 811, 815
# 9mobile: 809, 817, 818
NG_MOBILE_PREFIXES = [
    # MTN
    "803", "806", "813", "814", "816", "903", "906",
    # Airtel
    "701", "708", "802", "808",
    # Glo
    "805", "807", "811", "815",
    # 9mobile
    "809", "817", "818",
]


def _generate_ng_phone(rng: random.Random) -> str:
    """
    Generate Nigeria phone number: +234 + 3-digit mobile prefix + 7 digits
    => 10 digits after +234 (13 digits total, not counting '+')
    Example: +2348031234567
    """
    prefix = rng.choice(NG_MOBILE_PREFIXES)  # 3 digits
    rest = "".join(str(rng.randint(0, 9)) for _ in range(7))  # 7 digits
    return f"+234{prefix}{rest}"


def _generate_ng_name(rng: random.Random, gender: str) -> str:
    """Generate Nigerian name - very flexible: 1-4 words, English/local names"""
    first = rng.choice(NG_NAMES["male"] if gender == "male" else NG_NAMES["female"])
    
    # Use single roll for correct probabilities
    roll = rng.random()
    if roll < 0.25:
        # 25% chance of single word name
        return first
    elif roll < 0.55:
        # 30% chance of first + last name (2 words)
        last = rng.choice(NG_NAMES["last"])
        return f"{first} {last}"
    else:
        # 45% chance of first + middle + last (3 words)
        middle = rng.choice(NG_NAMES["male"] if gender == "male" else NG_NAMES["female"])
        last = rng.choice(NG_NAMES["last"])
        return f"{first} {middle} {last}"


def _safe_year_shift(d: date, years: int) -> date:
    """Safely shift a date by years, handling Feb 29 edge cases."""
    y = d.year + years
    try:
        return d.replace(year=y)
    except ValueError:
        # Handle Feb 29 -> Feb 28 for non-leap years
        return d.replace(year=y, day=28)


def _generate_ng_dob(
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


def _validate_ng_profile(profile: Dict[str, Any], today: Optional[date] = None) -> bool:
    """
    Auto-reject rules for NG profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Nigeria standards:
    - Full Name: Latin letters + spaces, 2-80 characters (1-4 words allowed, no middle/last name required)
    - State: Must be in NG_ADMIN (Nigeria has State/FCT, not like US standardization)
    - City: Must belong to state (City/LGA - Local Government Area is very common)
    - Postal Code: 6 digits, optional, format-only validation (no hard cross-field validation)
    - Phone: +234 + mobile (7/8/9) + 9 digits = 13 digits total, mobile prefixes, NO leading 0 after +234
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18
    - Street: Soft validation, allows landmark-based address, no house number required
    - NIN (National ID): 11 digits, optional field (does not encode DOB directly)
    
    NOTE: Nigeria is "mobile-first & landmark-based" market:
    - Phone: Common mistake is +23408... (extra 0) - should be +23480...
    - Address: Landmark-based, house number optional, don't hard-validate content
    - Name: Very flexible (1-4 words), don't require middle/last name
    - Postal Code: Optional and format-only, users rarely know exact ZIP
    - NIN: Important for KYC but should not hard-block signup
    """
    import re
    from datetime import datetime, date as _date
    
    today = today or _date.today()
    
    # Rule 1: Full Name - Latin letters + spaces, 2-80 characters
    # IMPORTANT: Very flexible - 1-4 words allowed, no middle/last name required
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 80:
        return False
    
    # Regex: Only Latin letters and spaces (no diacritics, no numbers)
    if not re.match(r'^[A-Za-z\s]{2,80}$', full_name):
        return False
    
    # Rule 2: Name must match gender (if name has multiple parts, check first name)
    gender = str(profile.get("gender", "")).lower().strip()
    if gender not in {"male", "female", "other"}:
        # Gender is optional in some systems, but if provided must be valid
        if gender:
            return False
    
    name_parts = full_name.split()
    if not name_parts:
        return False
    
    # Check first name against gender (single word names are OK)
    first = name_parts[0]
    if gender == "male":
        if first not in NG_NAMES["male"]:
            return False
    elif gender == "female":
        if first not in NG_NAMES["female"]:
            return False
    else:  # "", "other", or empty
        # Allow first name from either list for other/blank gender
        if first not in NG_NAMES["male"] and first not in NG_NAMES["female"]:
            return False
    
    # Rule 3: State exists - Nigeria has State/FCT (not like US standardization)
    state = str(profile.get("state_or_region", "")).strip()
    if state not in NG_ADMIN:
        return False
    
    # Rule 4: City exists in state
    city = str(profile.get("city", "")).strip()
    if city not in NG_ADMIN[state]["cities"]:
        return False
    
    # Rule 5: Postal Code - Optional, 6 digits (format-only validation)
    # NOTE: Nigeria postal codes are not always accurate per street
    # We do format-only validation, no hard cross-field validation
    postal_code = str(profile.get("postal_code", "")).strip()
    if postal_code:
        # If provided, must be 6 digits
        if len(postal_code) != 6 or not postal_code.isdigit():
            return False
    
    # Rule 6: Street - Soft validation (allows landmark-based address)
    # Nigeria addresses are landmark-based, house number optional
    # Format examples:
    # - "12 Adeola Odeku Street, Victoria Island" (with house number)
    # - "Near First Bank, Wuse 2" (landmark-based, no house number)
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 3:
        return False
    
    # Basic format check: must contain some letters and be reasonable length
    # Allow Latin letters, numbers, spaces, commas, etc.
    if not re.match(r'^[A-Za-z0-9\s/.,-]{3,200}$', street_address):
        return False
    
    # Rule 7: Phone - Must be +234 + 3-digit mobile prefix + 7 digits = 10 digits after +234
    # CRITICAL: NO leading 0 after +234 (common mistake: +23408... should be +23480...)
    phone = str(profile.get("phone", "")).strip()
    
    # Accept common local format: 0 + 10 digits (e.g. 08031234567)
    if phone.startswith("0") and len(phone) == 11 and phone.isdigit():
        phone = "+234" + phone[1:]
    
    # Normalize: 00234 / 234 -> +234
    if phone.startswith("00234"):
        phone = "+234" + phone[5:]
    elif phone.startswith("234") and not phone.startswith("+234"):
        phone = "+234" + phone[3:]
    
    if not phone.startswith("+234"):
        return False
    
    # Extract digits after +234
    phone_digits = phone[4:].replace(" ", "").replace("-", "")
    
    # Must be 10 digits after +234
    if len(phone_digits) != 10 or not phone_digits.isdigit():
        return False
    
    # Must NOT start with 0; must start with 7/8/9
    if phone_digits[0] not in ["7", "8", "9"]:
        return False
    
    # First 3 digits after +234 must be in NG_MOBILE_PREFIXES
    prefix = phone_digits[:3]
    if prefix not in NG_MOBILE_PREFIXES:
        return False
    
    # Rule 8: Birthday - ISO format (YYYY-MM-DD), valid date, age ≥18
    birthday = str(profile.get("birthday", ""))
    try:
        # Check format: YYYY-MM-DD
        if not re.match(r'^\d{4}-\d{2}-\d{2}$', birthday):
            return False
        
        birth_date = datetime.strptime(birthday, "%Y-%m-%d").date()
        if birth_date > today:
            return False
        age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
        
        # Age must be at least 18
        if age < 18 or age > 100:
            return False
        
        # Check for invalid dates (e.g., Feb 29 in non-leap years)
        if birth_date.month == 2 and birth_date.day == 29:
            # Check if it's a leap year
            if not (birth_date.year % 4 == 0 and (birth_date.year % 100 != 0 or birth_date.year % 400 == 0)):
                return False
    except (ValueError, TypeError):
        return False
    
    # Rule 9: NIN (National Identification Number) - Optional field, 11 digits
    # Format: 11 digits
    # Does NOT encode DOB directly
    nin = profile.get("nin", "").strip() if profile.get("nin") else ""
    if nin:
        # Must be 11 digits
        if len(nin) != 11 or not nin.isdigit():
            return False
    
    return True


def generate_ng_profile(seed: Optional[int] = None, today: Optional[date] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100% (time-stable via anchor)
    - No seed => random but still always passes validation
    
    Args:
        seed: Random seed for deterministic generation
        today: Reference date for DOB calculation (default: anchor date if seeded, else date.today())
    """
    rng = random.Random(seed)

    if today is None:
        today = NG_DETERMINISM_ANCHOR_TODAY if seed is not None else date.today()

    state = rng.choice(list(NG_ADMIN.keys()))
    state_data = NG_ADMIN[state]

    city = rng.choice(list(state_data["cities"].keys()))
    city_data = state_data["cities"][city]

    street_name = rng.choice(list(city_data.keys()))
    postal_code_base = city_data[street_name]
    
    # Postal code: Optional, 70% chance of empty, 30% chance of postal code
    if rng.random() < 0.7:
        postal_code = ""
    else:
        postal_code = f"{postal_code_base:06d}"

    gender = rng.choice(["male", "female"])
    full_name = _generate_ng_name(rng, gender)

    phone = _generate_ng_phone(rng)
    birthday = _generate_ng_dob(rng, today, 25, 65)
    
    # NIN (National ID) - Optional, 50% chance
    nin = ""
    if rng.random() < 0.5:
        # Generate 11 digits
        nin = "".join(str(rng.randint(0, 9)) for _ in range(11))

    # Generate street address (may include landmark or house number)
    if rng.random() < 0.4:
        # 40% chance of landmark-based address (no house number)
        landmarks = ["First Bank", "Shoprite", "Market", "Church", "Mosque", "School"]
        landmark = rng.choice(landmarks)
        street_address = f"Near {landmark}, {street_name}"
    else:
        # 60% chance of address with house number
        house_number = rng.randint(1, 999)
        street_address = f"{house_number} {street_name}"

    profile = {
        "country_iso_code": "NG",
        "country_name": get_country_name("NG"),
        "full_name": full_name,
        "city": city,
        "state_or_region": state,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }
    
    # Add NIN if generated
    if nin:
        profile["nin"] = nin

    if not _validate_ng_profile(profile, today=today):
        raise RuntimeError("NG profile generation failed validation unexpectedly.")

    return profile


# Export postal code ranges for compatibility
NG_POSTCODE_RANGES = {
    state: data["postcode_ranges"]
    for state, data in NG_ADMIN.items()
}

