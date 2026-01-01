"""
Myanmar (MM) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing states/cities/streets)
- City/Street -> exact postal code (no +/- variation)
- Exact street match (no substring)
- Deterministic via seed (same seed => same output)
"""
import random
from typing import Dict, Any, Optional
from datetime import date, timedelta

from .base import get_country_name


# Myanmar administrative hierarchy (State/Region -> City -> Streets with specific postal codes)
# Myanmar postal codes: 5 digits
MM_ADMIN: Dict[str, Dict[str, Any]] = {
    "Yangon": {
        "postcode_ranges": [(11000, 11999)],
        "cities": {
            "Yangon": {
                "Bogyoke Aung San Road": 11141,
                "Sule Pagoda Road": 11141,
                "Strand Road": 11141,
                "Anawrahta Road": 11141,
                "Mahabandoola Road": 11141,
            },
        },
    },
    "Mandalay": {
        # Note: Postal codes stored as integers (5000-5999), but formatted as 5-digit strings (05011-05999)
        "postcode_ranges": [(5000, 5999)],
        "cities": {
            "Mandalay": {
                "26th Street": 5011,
                "84th Street": 5011,
                "35th Street": 5011,
                "Zay Cho Market Road": 5011,
            },
        },
    },
    "Naypyidaw": {
        "postcode_ranges": [(15000, 15999)],
        "cities": {
            "Naypyidaw": {
                "Yaza Thingaha Road": 15011,
                "Ottara Thiri Road": 15011,
                "Zabuthiri Road": 15011,
            },
        },
    },
    "Bago": {
        "postcode_ranges": [(12000, 12999)],
        "cities": {
            "Bago": {
                "Main Road": 12011,
                "Shwemawdaw Pagoda Road": 12011,
            },
        },
    },
}

# Myanmar names dataset (common Burmese names)
MM_NAMES = {
    "male": [
        "Aung", "Kyaw", "Min", "Thant", "Htet", "Zaw", "Myo", "Naing",
        "Soe", "Win", "Tun", "Hlaing", "Thura", "Ye", "Phyo", "Zin",
        "Moe", "Thaw", "Htoo", "Lin",
    ],
    "female": [
        "Su", "Thida", "Hnin", "May", "Nwe", "Aye", "Khin", "Myint",
        "Hla", "Yin", "Wai", "Mon", "Ei", "Thuzar", "Phyu", "Zin",
        "Moe", "Thaw", "Htoo", "Lin",
    ],
    "last": [
        "Aung", "Kyaw", "Min", "Thant", "Htet", "Zaw", "Myo", "Naing",
        "Soe", "Win", "Tun", "Hlaing", "Thura", "Ye", "Phyo", "Zin",
        "Moe", "Thaw", "Htoo", "Lin",
    ],
}

# Myanmar mobile phone prefixes (after +95): 9 digits total, first digit usually 9
MM_MOBILE_PREFIX = ["9"]

# Determinism anchor for seeded runs
MM_DETERMINISM_ANCHOR_TODAY = date(2026, 1, 1)


def _generate_mm_phone(rng: random.Random) -> str:
    """Generate Myanmar phone number: +95 + 9 digits (mobile starts with 9)."""
    mobile_digit = rng.choice(MM_MOBILE_PREFIX)
    rest = "".join(str(rng.randint(0, 9)) for _ in range(8))
    return f"+95{mobile_digit}{rest}"


def _generate_mm_name(rng: random.Random, gender: str) -> str:
    first = rng.choice(MM_NAMES["male"] if gender == "male" else MM_NAMES["female"])
    last = rng.choice(MM_NAMES["last"])
    return f"{first} {last}"


def _safe_year_shift(d: date, years: int) -> date:
    """Safely shift a date by years, handling Feb 29 edge cases."""
    y = d.year + years
    try:
        return d.replace(year=y)
    except ValueError:
        # Handle Feb 29 -> Feb 28 for non-leap years
        return d.replace(year=y, day=28)


def _generate_mm_dob(
    rng: random.Random,
    today: date,
    min_age: int = 25,
    max_age: int = 65
) -> str:
    """
    Generate a date of birth that ensures the person's age on 'today' is strictly
    within [min_age, max_age] inclusive.
    """
    # Birthdate must be between:
    # earliest = today - (max_age+1 years) + 1 day
    # latest   = today - (min_age years)
    earliest = _safe_year_shift(today, -(max_age + 1)) + timedelta(days=1)
    latest = _safe_year_shift(today, -min_age)

    span = (latest - earliest).days
    dob = earliest + timedelta(days=rng.randint(0, span))  # inclusive
    return dob.strftime("%Y-%m-%d")


def _postcode_in_state_range(state_data: Dict[str, Any], postcode: int) -> bool:
    for lo, hi in state_data.get("postcode_ranges", []):
        if lo <= postcode <= hi:
            return True
    return False


def _validate_mm_profile(profile: Dict[str, Any], today: Optional[date] = None) -> bool:
    import re
    from datetime import datetime, date as _date

    today = today or _date.today()

    # State/Region exists
    state = str(profile.get("state_or_region", "")).strip()
    if state not in MM_ADMIN:
        return False
    state_data = MM_ADMIN[state]

    # City exists in state
    city = str(profile.get("city", "")).strip()
    if city not in state_data["cities"]:
        return False
    city_data = state_data["cities"][city]

    # Street address: require leading number + exact street name
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address:
        return False

    parts = street_address.split()
    if len(parts) < 2:
        return False

    house_no = parts[0]
    if not house_no.isdigit():
        return False
    house_int = int(house_no)
    if not (1 <= house_int <= 999):
        return False

    street_name = " ".join(parts[1:]).strip()
    if street_name not in city_data:
        return False

    # Postal code format + exact street mapping + in-state range
    postcode_str = str(profile.get("postal_code", "")).strip()
    if len(postcode_str) != 5 or not postcode_str.isdigit():
        return False
    postcode_int = int(postcode_str)

    expected_postcode = int(city_data[street_name])
    if postcode_int != expected_postcode:
        return False

    if not _postcode_in_state_range(state_data, postcode_int):
        return False

    # Phone: +95 + 9 digits, first digit 9
    phone = str(profile.get("phone", "")).replace(" ", "").replace("-", "")
    if not phone.startswith("+95"):
        return False
    digits = phone[3:]
    if len(digits) != 9 or not digits.isdigit():
        return False
    if digits[0] not in MM_MOBILE_PREFIX:
        return False

    # Gender + first name check
    gender = str(profile.get("gender", "")).lower().strip()
    full_name = str(profile.get("full_name", "")).strip()
    if gender not in {"male", "female"}:
        return False

    name_parts = full_name.split()
    if len(name_parts) < 2:
        return False
    first = name_parts[0]
    if gender == "male" and first not in MM_NAMES["male"]:
        return False
    if gender == "female" and first not in MM_NAMES["female"]:
        return False

    # Birthday: ISO, valid, not future, age 18-100
    birthday = str(profile.get("birthday", "")).strip()
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", birthday):
        return False
    try:
        birth_date = datetime.strptime(birthday, "%Y-%m-%d").date()
    except ValueError:
        return False

    if birth_date > today:
        return False

    age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
    if age < 18 or age > 100:
        return False

    return True


def generate_mm_profile(seed: Optional[int] = None, today: Optional[date] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100% (time-stable via anchor)
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    if today is None:
        today = MM_DETERMINISM_ANCHOR_TODAY if seed is not None else date.today()

    state = rng.choice(list(MM_ADMIN.keys()))
    state_data = MM_ADMIN[state]

    city = rng.choice(list(state_data["cities"].keys()))
    city_data = state_data["cities"][city]

    street_name = rng.choice(list(city_data.keys()))
    postcode = f"{int(city_data[street_name]):05d}"

    gender = rng.choice(["male", "female"])
    full_name = _generate_mm_name(rng, gender)

    phone = _generate_mm_phone(rng)
    birthday = _generate_mm_dob(rng, today, 25, 65)

    street_number = rng.randint(1, 999)
    street_address = f"{street_number} {street_name}"

    profile = {
        "country_iso_code": "MM",
        "country_name": get_country_name("MM"),
        "full_name": full_name,
        "city": city,
        "state_or_region": state,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postcode,
    }

    if not _validate_mm_profile(profile, today=today):
        raise RuntimeError("MM profile generation failed validation unexpectedly.")

    return profile


# Export postal code ranges for compatibility
MM_POSTCODE_RANGES = {state: data["postcode_ranges"] for state, data in MM_ADMIN.items()}

