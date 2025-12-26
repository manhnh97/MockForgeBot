"""
Luxembourg (LU) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing cantons/communes/cities/streets)
- City -> postal code (4 digits, very reliable, cross-check City ↔ ZIP via canton ranges)
- Street + house number usually required, apartment optional
- Deterministic via seed (same seed => same output)

NOTE: Luxembourg is "EU-clean & multilingual" market:
- Phone rules are country-specific (+352, 8–11 digits after +352, NO trunk 0 after +352)
- Address format is standardized (street + house number, apartment: appt / étage / bâtiment)
- Name is multilingual (FR/DE/LU) with diacritics (é, è, ä, ö, ü, ß…), 2–80 chars, 1–3 words
- Postal code is very reliable (4 digits, can cross-check City ↔ ZIP)
- National ID (Matricule) exists and is strong but should not hard-block signup (13 digits, encodes DOB)
"""
import random
from typing import Dict, Any, Optional
from datetime import date, datetime

from .base import get_country_name


# Luxembourg administrative hierarchy (Canton -> Commune/City -> Street + House number)
# Luxembourg postcodes: 4 digits, very reliable, can cross-check City ↔ ZIP
# This is a focused dataset for test purposes, not an exhaustive list.
LU_ADMIN: Dict[str, Dict[str, Any]] = {
    "Luxembourg": {
        "postcode_ranges": [(1000, 2999)],
        "cities": {
            # Luxembourg City core examples
            "Luxembourg": [1009, 1930, 1637],
        },
    },
    "Esch-sur-Alzette": {
        "postcode_ranges": [(4000, 4999)],
        "cities": {
            "Esch-sur-Alzette": [4011],
        },
    },
    "Grevenmacher": {
        "postcode_ranges": [(6600, 6699)],
        "cities": {
            "Wasserbillig": [6601],
        },
    },
}


# Luxembourgish/French/German names dataset (with diacritics, 1–3 words, can have middle name)
LU_NAMES = {
    "male": [
        "Jean", "Marc", "Luc", "Paul", "Michel", "Claude", "François", "Pierre",
        "André", "Laurent", "Robert", "Georges",
        "Hans", "Peter", "Thomas", "Michael", "Andreas", "Stefan", "Johan",
    ],
    "female": [
        "Marie", "Anne", "Sophie", "Claire", "Julie", "Camille", "Emma", "Chloé",
        "Léa", "Laura", "Isabelle", "Sarah",
        "Anna", "Lisa", "Laura", "Maria", "Sofia",
    ],
    "last": [
        "Schmit", "Muller", "Müller", "Schneider", "Weber", "Wagner", "Hoffmann",
        "Klein", "Lévy", "Simon", "Dubois", "Martin", "Bernard", "Petit",
    ],
}


# Luxembourg phone format: +352 followed by 8–11 digits (no trunk 0)
# There is no strict public mobile prefix rule; both mobile and landline may be acceptable
# for general contact. OTP flows typically prefer mobile but without hard prefix validation.


def _generate_lu_phone(rng: random.Random) -> str:
    """
    Generate Luxembourg phone number: +352 + 8–11 digits, first digit after +352 MUST NOT be 0.
    """
    length = rng.randint(8, 11)  # digits after +352
    first_digit = str(rng.randint(1, 9))  # no leading 0 after +352
    rest = "".join(str(rng.randint(0, 9)) for _ in range(length - 1))
    return f"+352{first_digit}{rest}"


def _generate_lu_name(rng: random.Random, gender: str) -> str:
    """
    Generate Luxembourgish name - FR/DE/LU with diacritics, 1–3 words, can have middle name.
    """
    first = rng.choice(LU_NAMES["male"] if gender == "male" else LU_NAMES["female"])
    last = rng.choice(LU_NAMES["last"])

    # 25% chance of first only (1 word) – rare but possible
    if rng.random() < 0.25:
        return first

    # 50% chance of first + last (2 words)
    if rng.random() < 0.75:
        return f"{first} {last}"

    # 25% chance of first + middle + last (3 words)
    middle = rng.choice(LU_NAMES["male"] if gender == "male" else LU_NAMES["female"])
    return f"{first} {middle} {last}"


def _generate_lu_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _generate_lu_matricule(rng: random.Random, dob: str) -> str:
    """
    Generate Luxembourg Matricule (simplified model for QA):
    - 13 digits total
    - First 8 digits = YYYYMMDD (DOB)
    - Last 5 digits = random sequence (no checksum logic enforced here)
    """
    birth_date = datetime.strptime(dob, "%Y-%m-%d").date()
    prefix = f"{birth_date.year:04d}{birth_date.month:02d}{birth_date.day:02d}"
    suffix = "".join(str(rng.randint(0, 9)) for _ in range(5))
    return prefix + suffix


def _validate_lu_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for LU profiles.
    Returns True if profile is valid, False if should be rejected.

    Validation rules based on Luxembourg standards:
    - Full Name: FR/DE/LU with diacritics (é, è, ä, ö, ü, ß…), 2–80 characters (1–3 words)
    - Canton: Must be in LU_ADMIN (Luxembourg uses "Canton"/Commune, not US State)
    - City: Must belong to canton
    - Postal Code: 4 digits, cross-checked against canton postcode ranges
    - Phone: +352 + 8–11 digits (no trunk 0 after +352, normalize 00352)
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18, DOB accurate
    - Street: Street + house number typically required, apartment optional
    - Matricule (National ID): Optional field, 13 digits, first 8 digits = YYYYMMDD (DOB)
    """
    import re
    from datetime import datetime, date

    # Rule 1: Full Name – FR/DE/LU with diacritics, 2–80 chars
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 80:
        return False

    # Allow Latin with diacritics + ß + spaces + apostrophes + hyphens
    if not re.match(r"^[A-Za-zÀ-ÖØ-öø-ÿß\s'-]{2,80}$", full_name):
        return False

    # Rule 2: Canton exists
    canton = str(profile.get("state_or_region", "")).strip()
    if canton not in LU_ADMIN:
        return False

    # Rule 3: City exists in canton
    city = str(profile.get("city", "")).strip()
    canton_data = LU_ADMIN[canton]
    if city not in canton_data["cities"]:
        return False

    # Rule 4: Postal Code – 4 digits, must fall in canton postcode ranges
    postal_code = str(profile.get("postal_code", "")).strip()
    if not postal_code or len(postal_code) != 4 or not postal_code.isdigit():
        return False

    postal_code_int = int(postal_code)
    pc_ok = False
    for lo, hi in canton_data["postcode_ranges"]:
        if lo <= postal_code_int <= hi:
            pc_ok = True
            break
    if not pc_ok:
        return False

    # Rule 5: Street – street + house number typically required, apartment optional
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 5:
        return False

    if not re.match(r"^[A-Za-zÀ-ÖØ-öø-ÿß0-9\s/.,-]{5,200}$", street_address):
        return False

    # Rule 6: Phone – +352 + 8–11 digits, no leading 0 after +352
    phone = str(profile.get("phone", "")).strip()

    # Normalize 00352 -> +352
    if phone.startswith("00352"):
        phone = "+352" + phone[5:]

    if not phone.startswith("+352"):
        return False

    digits = phone[4:].replace(" ", "").replace("-", "")
    if not digits.isdigit() or not (8 <= len(digits) <= 11):
        return False

    # No trunk 0 after +352
    if digits[0] == "0":
        return False

    # Rule 7: Birthday – ISO, age ≥18, not future, leap year-safe
    birthday = str(profile.get("birthday", ""))
    try:
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", birthday):
            return False

        birth_date = datetime.strptime(birthday, "%Y-%m-%d").date()
        today = date.today()
        age = today.year - birth_date.year - (
            (today.month, today.day) < (birth_date.month, birth_date.day)
        )

        if age < 18 or age > 100:
            return False

        if birth_date.month == 2 and birth_date.day == 29:
            if not (birth_date.year % 4 == 0 and (birth_date.year % 100 != 0 or birth_date.year % 400 == 0)):
                return False

        if birth_date > today:
            return False
    except (ValueError, TypeError):
        return False

    # Rule 8: Matricule (optional) – 13 digits, first 8 digits = YYYYMMDD (DOB)
    national_id = profile.get("national_id", "")
    national_id = national_id.strip() if isinstance(national_id, str) else ""

    if national_id:
        if not national_id.isdigit() or len(national_id) != 13:
            return False

        birth_date = datetime.strptime(birthday, "%Y-%m-%d").date()
        expected_prefix = f"{birth_date.year:04d}{birth_date.month:02d}{birth_date.day:02d}"
        if national_id[:8] != expected_prefix:
            return False

    return True


def generate_lu_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    canton = rng.choice(list(LU_ADMIN.keys()))
    canton_data = LU_ADMIN[canton]

    city_name = rng.choice(list(canton_data["cities"].keys()))
    city_postcodes = canton_data["cities"][city_name]
    postal_code = str(rng.choice(city_postcodes))

    gender = rng.choice(["male", "female"])
    birthday = _generate_lu_dob(rng, 25, 65)
    full_name = _generate_lu_name(rng, gender)

    phone = _generate_lu_phone(rng)

    # Street address: "{street_name} {house_number}[, appt X]"
    street_names = [
        "Avenue de la Liberté",
        "Rue Goethe",
        "Boulevard Royal",
        "Rue de Hollerich",
        "Rue du Fort Bourbon",
        "Rue des Bains",
    ]
    street_name = rng.choice(street_names)
    house_number = rng.randint(1, 200)

    if rng.random() < 0.3:
        apt_type = rng.choice(["appt", "étage", "bâtiment"])
        apt_number = rng.randint(1, 50)
        street_address = f"{street_name} {house_number}, {apt_type} {apt_number}"
    else:
        street_address = f"{street_name} {house_number}"

    profile = {
        "country_iso_code": "LU",
        "country_name": get_country_name("LU"),
        "full_name": full_name,
        "city": city_name,
        "state_or_region": canton,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }

    # Matricule is optional (40% chance) – strong ID, but should not hard-block signup flows
    if rng.random() < 0.4:
        profile["national_id"] = _generate_lu_matricule(rng, birthday)

    if not _validate_lu_profile(profile):
        raise RuntimeError("LU profile generation failed validation unexpectedly.")

    return profile


# Export postcode ranges for compatibility (canton-level ranges)
LU_POSTCODE_RANGES: Dict[str, Any] = {
    canton: data["postcode_ranges"] for canton, data in LU_ADMIN.items()
}


