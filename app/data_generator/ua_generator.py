"""
Ukraine (UA) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing oblasts/cities/streets)
- City/Street -> postal code (format-only validation, no hard cross-field check)
- Deterministic via seed (same seed => same output)
"""
import re
import random
from typing import Dict, Any, List, Tuple, Optional
from datetime import date, timedelta

from .base import get_country_name

# Determinism anchor for seeded runs
UA_DETERMINISM_ANCHOR_TODAY = date(2026, 1, 1)

# Ukraine administrative hierarchy (Oblast -> City -> Streets with postal codes)
# Ukraine postal codes: 5 digits
UA_ADMIN: Dict[str, Dict[str, Any]] = {
    "Kyiv": {
        "postcode_ranges": [(1000, 6999)],  # compatibility / broad (formatted as 01000-06999)
        "cities": {
            "Kyiv": {
                "Khreshchatyk": "01001",
                "Velyka Vasylkivska": "01004",
                "Bohdana Khmelnytskoho": "01030",
                "Volodymyrska": "01034",
                "Mykhaila Hrushevskoho": "01021",
            },
            "Irpin": {
                "Soborna": "08200",
                "Kyivska": "08201",
            },
        },
    },
    "Lviv": {
        "postcode_ranges": [(79000, 79999)],  # compatibility / broad
        "cities": {
            "Lviv": {
                "Svobody Avenue": "79000",
                "Hrushevskoho": "79005",
                "Shevchenko": "79008",
                "Doroshenka": "79000",
            },
            "Drohobych": {
                "Shevchenko": "82100",
                "Stryiska": "82101",
            },
        },
    },
    "Kharkiv": {
        "postcode_ranges": [(61000, 61999)],
        "cities": {
            "Kharkiv": {
                "Sumska": "61000",
                "Pushkinska": "61002",
                "Nauky Avenue": "61166",
                "Moskovskyi Avenue": "61000",
            },
        },
    },
    "Odesa": {
        "postcode_ranges": [(65000, 65999)],
        "cities": {
            "Odesa": {
                "Deribasivska": "65000",
                "Primorskyi Boulevard": "65000",
                "Hretska": "65000",
                "Rishelievska": "65000",
            },
        },
    },
    "Dnipropetrovsk": {
        "postcode_ranges": [(49000, 49999)],
        "cities": {
            "Dnipro": {
                "Dmytra Yavornytskoho": "49000",
                "Karl Marks Avenue": "49000",
                "Naberezhna": "49000",
            },
        },
    },
    "Donetsk": {
        "postcode_ranges": [(83000, 83999)],  # compatibility / broad
        "cities": {
            "Mariupol": {
                "Myru Avenue": "87500",
                "Hretska": "87500",
            },
        },
    },
    "Zaporizhzhia": {
        "postcode_ranges": [(69000, 69999)],
        "cities": {
            "Zaporizhzhia": {
                "Sobornyi Avenue": "69000",
                "Lenina": "69000",
            },
        },
    },
}

# Ukrainian names dataset (transliterated for compatibility)
UA_NAMES = {
    "male": [
        "Oleksandr", "Dmytro", "Andrii", "Mykhailo", "Serhii", "Vadym", "Ivan",
        "Yurii", "Viktor", "Oleh", "Roman", "Volodymyr", "Pavlo", "Bohdan",
        "Taras", "Ihor", "Maksym", "Denys", "Artem", "Kyrylo"
    ],
    "female": [
        "Olena", "Tetiana", "Nataliia", "Iryna", "Oksana", "Viktoriia", "Yuliia",
        "Mariia", "Anastasiia", "Kateryna", "Olha", "Valentyna", "Svitlana",
        "Hanna", "Liudmyla", "Nadiia", "Inna", "Dariia", "Sofiya", "Yana"
    ],
    "last": [
        "Melnyk", "Shevchenko", "Kovalenko", "Bondarenko", "Tkachenko", "Kravchenko",
        "Kovalchuk", "Shevchuk", "Savchenko", "Petrenko", "Klymenko", "Pavlenko",
        "Moroz", "Lysenko", "Romanenko", "Petrov", "Kravchuk", "Oliynyk", "Shevchuk",
        "Marchenko"
    ],
}

# Ukraine mobile phone prefixes (after +380)
# Common mobile operators: 50, 63, 66, 67, 68, 73, 93, 95, 96, 97, 98, 99
UA_MOBILE_PREFIXES: List[str] = ["50", "63", "66", "67", "68", "73", "93", "95", "96", "97", "98", "99"]


def _pick_ua_postcode_from_ranges(rng: random.Random, ranges: List[Tuple[int, int]]) -> str:
    lo, hi = rng.choice(ranges)
    return f"{rng.randint(lo, hi):05d}"


def _normalize_ua_phone(phone: str) -> str:
    """Normalize Ukraine phone number to +380 format."""
    p = phone.strip().replace(" ", "").replace("-", "")
    # 00380... -> +380...
    if p.startswith("00380"):
        p = "+380" + p[5:]
    # 380... -> +380... (but not if already +380...)
    elif p.startswith("380") and not p.startswith("+380"):
        p = "+380" + p[3:]
    # local 0XXXXXXXXX -> +380XXXXXXXXX (drop the leading 0)
    elif p.startswith("0") and len(p) == 10 and p.isdigit():
        p = "+380" + p[1:]
    return p


def _generate_ua_phone(rng: random.Random) -> str:
    """Generate Ukraine phone number: +380 + 2-digit prefix + 7 digits (9 digits after +380)"""
    # Format: +380 + 2-digit prefix (50/63/66/67/68/73/93/95/96/97/98/99) + 7 digits
    # Example: +380501234567
    prefix = rng.choice(UA_MOBILE_PREFIXES)
    rest = "".join(str(rng.randint(0, 9)) for _ in range(7))
    return f"+380{prefix}{rest}"


def _generate_ua_name(rng: random.Random, gender: str) -> str:
    if gender.lower() == "male":
        first_name = rng.choice(UA_NAMES["male"])
    else:
        first_name = rng.choice(UA_NAMES["female"])
    last_name = rng.choice(UA_NAMES["last"])
    return f"{first_name} {last_name}"


def _safe_year_shift(d: date, years: int) -> date:
    """Safely shift a date by years, handling Feb 29 edge cases."""
    y = d.year + years
    try:
        return d.replace(year=y)
    except ValueError:
        # Handle Feb 29 -> Feb 28 for non-leap years
        return d.replace(year=y, day=28)


def _generate_ua_dob(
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


def _validate_ua_profile(profile: Dict[str, Any], today: Optional[date] = None) -> bool:
    """
    Auto-reject rules for UA profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Ukraine standards:
    - Full Name: Latin letters + spaces, 2-50 characters
    - Oblast: Must be in UA_ADMIN (Ukraine uses "Oblast" not "State")
    - City: Must belong to oblast
    - Postal Code: 5 digits, format-only validation
    - Phone: +380 + 2-digit prefix (50/63/66/67/68/73/93/95/96/97/98/99) + 7 digits
    - Birthday: ISO format (YYYY-MM-DD), valid date, age [25, 65] (strict bounds)
    - Street: Street name + house number format
    """
    import re
    from datetime import datetime
    
    if today is None:
        today = date.today()
    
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
        if first_name not in UA_NAMES["male"]:
            return False
    elif gender == "female":
        if first_name not in UA_NAMES["female"]:
            return False
    
    # Rule 3: Oblast exists - Ukraine uses "Oblast" not "State"
    oblast = str(profile.get("state_or_region", "")).strip()
    if oblast not in UA_ADMIN:
        return False
    
    oblast_data = UA_ADMIN[oblast]
    
    # Rule 4: City exists in oblast
    city = str(profile.get("city", "")).strip()
    if city not in oblast_data["cities"]:
        return False
    
    city_data = oblast_data["cities"][city]
    
    # Rule 5: Postal Code - Must be 5 digits
    postcode = str(profile.get("postal_code", "")).strip()
    if len(postcode) != 5 or not postcode.isdigit():
        return False
    
    # Rule 6: Street validation - extract street name from address
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address:
        return False
    
    # Extract street name (remove house number)
    street_parts = street_address.split()
    if len(street_parts) < 2:
        return False
    
    # Last part should be house number
    if not street_parts[-1].isdigit():
        return False
    
    street_name = " ".join(street_parts[:-1])
    
    # Check if street exists in city
    if street_name not in city_data:
        return False
    
    # Rule 7: Phone - Must be +380 + 2-digit prefix + 7 digits (9 digits after +380)
    phone_raw = str(profile.get("phone", ""))
    phone = _normalize_ua_phone(phone_raw)
    
    # Must match +380 + 2-digit prefix + 7 digits = 9 digits after +380
    if not re.fullmatch(r"\+380\d{9}", phone):
        return False
    
    # Check prefix is valid mobile operator
    prefix = phone[4:6]  # After +380
    if prefix not in UA_MOBILE_PREFIXES:
        return False
    
    # Rule 8: Birthday - ISO format (YYYY-MM-DD), valid date, age [25, 65] (strict bounds)
    birthday = str(profile.get("birthday", ""))
    try:
        # Check format: YYYY-MM-DD
        if not re.match(r'^\d{4}-\d{2}-\d{2}$', birthday):
            return False
        
        birth_date = datetime.strptime(birthday, "%Y-%m-%d").date()
        if birth_date > today:
            return False
        age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
        
        # Age must be between 25 and 65 (strict bounds matching generator)
        if age < 25 or age > 65:
            return False
        
        # Check for invalid dates (e.g., Feb 29 in non-leap years)
        if birth_date.month == 2 and birth_date.day == 29:
            # Check if it's a leap year
            if not (birth_date.year % 4 == 0 and (birth_date.year % 100 != 0 or birth_date.year % 400 == 0)):
                return False
    except (ValueError, TypeError):
        return False
    
    return True


def generate_ua_profile(seed: Optional[int] = None, today: Optional[date] = None) -> Dict[str, Any]:
    """
    Generate a complete Ukraine profile following strict administrative hierarchy.
    Flow: Oblast → City → Street → Phone → Name → DOB
    
    Deterministic generator:
    - Same seed => same output 100% (time-stable via anchor)
    - No seed => random but still always passes validation
    
    Args:
        seed: Random seed for deterministic generation
        today: Reference date for DOB calculation (default: anchor date if seeded, else date.today())
    """
    rng = random.Random(seed)
    
    if today is None:
        today = UA_DETERMINISM_ANCHOR_TODAY if seed is not None else date.today()
    
    max_attempts = 50
    for attempt in range(max_attempts):
        oblast = rng.choice(list(UA_ADMIN.keys()))
        oblast_data = UA_ADMIN[oblast]

        city = rng.choice(list(oblast_data["cities"].keys()))
        city_data = oblast_data["cities"][city]

        street_name = rng.choice(list(city_data.keys()))
        postal_code = city_data[street_name]

        gender = rng.choice(["male", "female"])
        full_name = _generate_ua_name(rng, gender)

        phone = _generate_ua_phone(rng)
        birthday = _generate_ua_dob(rng, today, 25, 65)

        house_number = rng.randint(1, 200)
        street_address = f"{street_name} {house_number}"

        profile = {
            "country_iso_code": "UA",
            "country_name": get_country_name("UA"),
            "full_name": full_name,
            "city": city,
            "state_or_region": oblast,
            "gender": gender,
            "birthday": birthday,
            "phone": phone,
            "street_address": street_address,
            "postal_code": postal_code,
        }

        if _validate_ua_profile(profile, today=today):
            return profile

    # Fallback with known good combination
    oblast = rng.choice(list(UA_ADMIN.keys()))
    oblast_data = UA_ADMIN[oblast]
    city = rng.choice(list(oblast_data["cities"].keys()))
    city_data = oblast_data["cities"][city]
    street_name = rng.choice(list(city_data.keys()))
    postal_code = city_data[street_name]
    gender = rng.choice(["male", "female"])
    full_name = _generate_ua_name(rng, gender)
    phone = _generate_ua_phone(rng)
    birthday = _generate_ua_dob(rng, today, 25, 65)
    house_number = rng.randint(1, 200)
    street_address = f"{street_name} {house_number}"
    
    profile = {
        "country_iso_code": "UA",
        "country_name": get_country_name("UA"),
        "full_name": full_name,
        "city": city,
        "state_or_region": oblast,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }
    
    if not _validate_ua_profile(profile, today=today):
        raise RuntimeError("UA fallback profile failed validation unexpectedly.")
    return profile


# Export postcode ranges for compatibility (oblast-level)
# Computed dynamically from actual street postcodes to ensure consistency
UA_POSTCODE_RANGES = {
    oblast: [
        (
            min(int(pc) for city_map in data["cities"].values() for pc in city_map.values()),
            max(int(pc) for city_map in data["cities"].values() for pc in city_map.values()),
        )
    ]
    for oblast, data in UA_ADMIN.items()
}

