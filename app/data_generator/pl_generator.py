"""
Poland (PL) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing voivodeships/cities/streets)
- City/Street -> exact kod pocztowy (no +/- variation)
- Exact street match (no substring)
- Deterministic via seed (same seed => same output)
"""
import random
from typing import Dict, Any, Optional
from datetime import date, timedelta

from .base import get_country_name


# Poland administrative hierarchy (Voivodeship -> City -> Streets with specific postal codes)
# Poland postal codes: 2 digits + hyphen + 3 digits (12-345)
PL_ADMIN: Dict[str, Dict[str, Any]] = {
    "Mazowieckie": {
        "postcode_ranges": [(0, 99)],
        "cities": {
            "Warszawa": {
                "Krakowskie Przedmieście": "00-001",
                "Nowy Świat": "00-002",
                "Marszałkowska": "00-003",
                "Aleje Jerozolimskie": "00-004",
            },
        },
    },
    "Małopolskie": {
        "postcode_ranges": [(30, 39)],
        "cities": {
            "Kraków": {
                "Rynek Główny": "31-001",
                "Floriańska": "31-002",
                "Grodzka": "31-003",
            },
        },
    },
    "Śląskie": {
        "postcode_ranges": [(40, 49)],
        "cities": {
            "Katowice": {
                "Mariacka": "40-001",
                "Stawowa": "40-002",
            },
            "Gliwice": {
                "Zwycięstwa": "44-001",
            },
        },
    },
    "Dolnośląskie": {
        "postcode_ranges": [(50, 59)],
        "cities": {
            "Wrocław": {
                "Rynek": "50-001",
                "Świdnicka": "50-002",
            },
        },
    },
}

# Polish names dataset
PL_NAMES = {
    "male": [
        "Jan", "Piotr", "Krzysztof", "Andrzej", "Tomasz", "Paweł", "Marcin",
        "Michał", "Marek", "Jakub", "Łukasz", "Adam", "Kamil", "Dawid",
        "Szymon", "Mateusz", "Bartosz", "Wojciech", "Maciej", "Rafał",
    ],
    "female": [
        "Anna", "Maria", "Katarzyna", "Magdalena", "Agnieszka", "Barbara",
        "Ewa", "Aleksandra", "Natalia", "Karolina", "Monika", "Joanna",
        "Justyna", "Paulina", "Patrycja", "Weronika", "Sylwia", "Dominika",
        "Marta", "Julia",
    ],
    "last": [
        "Nowak", "Kowalski", "Wiśniewski", "Wójcik", "Kowalczyk", "Kamiński",
        "Lewandowski", "Zieliński", "Szymański", "Woźniak", "Dąbrowski", "Kozłowski",
        "Jankowski", "Mazur", "Kwiatkowski", "Krawczyk", "Piotrowski", "Grabowski",
        "Nowakowski", "Pawłowski",
    ],
}

# Poland mobile phone prefixes (after +48): typically 9 digits starting with 5, 6, 7, 8, or 9
PL_MOBILE_PREFIX = ["5", "6", "7", "8", "9"]


# Removed _generate_pl_postcode - postcodes are now exact per street


def _generate_pl_phone(rng: random.Random) -> str:
    """Generate Poland phone number: +48 + 9 digits (mobile starts with 5-9)"""
    mobile_digit = rng.choice(PL_MOBILE_PREFIX)
    rest = "".join(str(rng.randint(0, 9)) for _ in range(8))
    return f"+48{mobile_digit}{rest}"


def _generate_pl_name(rng: random.Random, gender: str) -> str:
    first = rng.choice(PL_NAMES["male"] if gender == "male" else PL_NAMES["female"])
    last = rng.choice(PL_NAMES["last"])
    return f"{first} {last}"


def _safe_year_shift(d: date, years: int) -> date:
    """Safely shift a date by N years, handling Feb 29 edge cases."""
    y = d.year + years
    try:
        return d.replace(year=y)
    except ValueError:
        return d.replace(year=y, day=28)  # Feb 29 -> Feb 28


def _generate_pl_dob(rng: random.Random, min_age: int = 25, max_age: int = 65, today: Optional[date] = None) -> str:
    """Generate DOB ensuring age is strictly in [min_age, max_age] range."""
    today = today or date.today()
    earliest = _safe_year_shift(today, -(max_age + 1)) + timedelta(days=1)
    latest = _safe_year_shift(today, -min_age)
    span = (latest - earliest).days
    dob = earliest + timedelta(days=rng.randint(0, span))  # inclusive
    return dob.strftime("%Y-%m-%d")


def _validate_pl_profile(profile: Dict[str, Any], today: Optional[date] = None) -> bool:
    """
    Auto-reject rules for PL profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Poland standards:
    - Full Name: Latin + Polish diacritics (ą, ć, ę, ł, ń, ó, ś, ż, ź), 2-50 chars
    - Voivodeship: Must be in PL_ADMIN (Poland uses "Voivodeship" not "State")
    - City: Must belong to voivodeship
    - Postal Code: Format XX-XXX (2 digits + hyphen + 3 digits)
    - Phone: +48 + 9 digits, mobile typically starts with 5, 6, 7
    - Birthday: ISO format (YYYY-MM-DD), valid date, age 18-100
    - Street: Street name + building number format
    """
    import re
    from datetime import datetime, date
    
    # Rule 1: Full Name - Latin + Polish diacritics, 2-50 characters
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 50:
        return False
    
    # Regex: Latin alphabet + Polish diacritics + spaces
    # Polish special chars: ą, ć, ę, ł, ń, ó, ś, ż, ź (both uppercase and lowercase)
    if not re.match(r'^[A-Za-zĄĆĘŁŃÓŚŻŹąćęłńóśżź\s]{2,50}$', full_name):
        return False
    
    # Rule 2: Name must match gender
    gender = str(profile.get("gender", "")).lower().strip()
    if gender not in {"male", "female"}:
        return False
    
    name_parts = full_name.split()
    if len(name_parts) < 2:
        return False
    
    first = name_parts[0]
    if gender == "male" and first not in PL_NAMES["male"]:
        return False
    if gender == "female" and first not in PL_NAMES["female"]:
        return False
    
    # Rule 3: Voivodeship exists - Poland uses "Voivodeship" not "State"
    voivodeship = str(profile.get("state_or_region", "")).strip()
    if voivodeship not in PL_ADMIN:
        return False
    
    # Rule 4: City exists in voivodeship
    city = str(profile.get("city", "")).strip()
    if city not in PL_ADMIN[voivodeship]["cities"]:
        return False
    
    # Rule 5: Postal Code - Format XX-XXX (2 digits + hyphen + 3 digits)
    postcode = str(profile.get("postal_code", "")).strip()
    
    # Normalize: accept both XX-XXX and XXXXX (without hyphen)
    # If no hyphen, insert it after 2 digits
    if "-" not in postcode:
        if len(postcode) == 5 and postcode.isdigit():
            postcode = f"{postcode[:2]}-{postcode[2:]}"
        else:
            return False
    
    # Validate format: must be XX-XXX
    if len(postcode) != 6 or postcode[2] != "-":
        return False
    
    postcode_parts = postcode.split("-")
    if len(postcode_parts) != 2 or len(postcode_parts[0]) != 2 or len(postcode_parts[1]) != 3:
        return False
    if not postcode_parts[0].isdigit() or not postcode_parts[1].isdigit():
        return False
    
    # Rule 6: Street exact match
    street_address = str(profile.get("street_address", "")).strip()
    street_parts = street_address.split()
    if len(street_parts) < 2:
        return False
    
    # Extract street name (everything except last part which should be building number)
    street_name = " ".join(street_parts[:-1])
    
    city_data = PL_ADMIN[voivodeship]["cities"][city]
    if street_name not in city_data:
        return False
    
    # Rule 7: Postal code must match street exactly
    expected_postcode = city_data[street_name]
    if postcode != expected_postcode:
        return False
    
    # Optional: Validate that first two digits fall within voivodeship postcode_ranges
    voivodeship_data = PL_ADMIN[voivodeship]
    postcode_prefix_int = int(postcode_parts[0])
    prefix_matches = False
    for lo, hi in voivodeship_data["postcode_ranges"]:
        if lo <= postcode_prefix_int <= hi:
            prefix_matches = True
            break
    if not prefix_matches:
        return False
    
    # Rule 8: Phone - Must be +48 + 9 digits
    phone = str(profile.get("phone", "")).strip()
    if not phone.startswith("+48"):
        return False
    
    # Extract digits after +48
    phone_digits = phone[3:].replace(" ", "").replace("-", "")
    if len(phone_digits) != 9 or not phone_digits.isdigit():
        return False
    
    # Mobile typically starts with 5, 6, 7 (most common), but also accept 8, 9
    if phone_digits[0] not in PL_MOBILE_PREFIX:
        return False
    
    # Rule 9: Birthday - ISO format (YYYY-MM-DD), valid date, age 18-100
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


def generate_pl_profile(seed: Optional[int] = None, today: Optional[date] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    - Pass today for deterministic date-dependent fields (DOB, age validation)
    """
    rng = random.Random(seed)

    voivodeship = rng.choice(list(PL_ADMIN.keys()))
    voivodeship_data = PL_ADMIN[voivodeship]

    city = rng.choice(list(voivodeship_data["cities"].keys()))
    city_data = voivodeship_data["cities"][city]

    street_name = rng.choice(list(city_data.keys()))
    postcode = city_data[street_name]  # exact, no variation

    gender = rng.choice(["male", "female"])
    full_name = _generate_pl_name(rng, gender)

    phone = _generate_pl_phone(rng)
    birthday = _generate_pl_dob(rng, 25, 65, today=today)

    street_number = rng.randint(1, 200)
    street_address = f"{street_name} {street_number}"

    profile = {
        "country_iso_code": "PL",
        "country_name": get_country_name("PL"),
        "full_name": full_name,
        "city": city,
        "state_or_region": voivodeship,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postcode,
    }

    if not _validate_pl_profile(profile, today=today):
        raise RuntimeError("PL profile generation failed validation unexpectedly.")

    return profile


# Export postal code ranges for compatibility
PL_POSTCODE_RANGES = {
    voivodeship: data["postcode_ranges"]
    for voivodeship, data in PL_ADMIN.items()
}

