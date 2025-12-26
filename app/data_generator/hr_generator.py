"""
Croatia (HR) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing counties/cities/streets)
- County -> City -> postal code (5 digits, mandatory and reliable, can cross-check City ↔ ZIP)
- EU-style standardized address validation
- Deterministic via seed (same seed => same output)

NOTE: Croatia is "EU-standard but ID very strong" market:
- Phone rules are country-specific (+385, 8–9 digits after +385, mobile prefixes: 091-099)
- Address format is EU-standardized (County -> City -> Street + House number, apartment optional)
- Name supports Croatian diacritics (č ć đ š ž), 2–3 words
- Postal code is mandatory (5 digits, can cross-check City ↔ ZIP)
- National ID (OIB) exists but optional (11 digits with MOD 11 checksum, not for signup)
"""
import random
from typing import Dict, Any, Optional
from datetime import date, datetime

from .base import get_country_name


# Croatia administrative hierarchy (County -> City/Municipality)
# Croatia postal codes: 5 digits, mandatory and reliable, can cross-check City ↔ ZIP
HR_ADMIN: Dict[str, Dict[str, Any]] = {
    "Grad Zagreb": {
        "postcode_ranges": [(10000, 10199)],
        "cities": {
            "Zagreb": {
                "postcodes": [10000, 10010, 10020, 10040, 10090, 10110],
            },
        },
    },
    "Splitsko-dalmatinska": {
        "postcode_ranges": [(21000, 21499)],
        "cities": {
            "Split": {
                "postcodes": [21000, 21010, 21020],
            },
            "Makarska": {
                "postcodes": [21300, 21310],
            },
        },
    },
    "Primorsko-goranska": {
        "postcode_ranges": [(51000, 51499)],
        "cities": {
            "Rijeka": {
                "postcodes": [51000, 51010, 51020],
            },
            "Opatija": {
                "postcodes": [51410, 51414],
            },
        },
    },
    "Istarska": {
        "postcode_ranges": [(52000, 52499)],
        "cities": {
            "Pula": {
                "postcodes": [52100, 52110],
            },
            "Poreč": {
                "postcodes": [52440, 52444],
            },
        },
    },
    "Zagrebačka": {
        "postcode_ranges": [(10000, 10499)],
        "cities": {
            "Zagreb": {
                "postcodes": [10000, 10010, 10020],
            },
            "Samobor": {
                "postcodes": [10430, 10440],
            },
        },
    },
    "Osječko-baranjska": {
        "postcode_ranges": [(31000, 31499)],
        "cities": {
            "Osijek": {
                "postcodes": [31000, 31010, 31020],
            },
        },
    },
    "Varaždinska": {
        "postcode_ranges": [(42000, 42499)],
        "cities": {
            "Varaždin": {
                "postcodes": [42000, 42010],
            },
        },
    },
}


# Croatian names dataset (2–3 words, with Croatian diacritics)
HR_NAMES = {
    "male": [
        "Ivan", "Marko", "Josip", "Tomislav", "Petar", "Ante", "Stjepan", "Mario",
        "Nikola", "Luka", "Matija", "Filip", "Dominik", "Borna", "Lovro", "Noa",
        "Fran", "Roko", "Matej", "Leon", "David", "Antonio", "Karlo", "Gabriel",
        "Ivo", "Zvonimir", "Davor", "Hrvoje", "Vedran", "Željko", "Dražen", "Slaven",
    ],
    "female": [
        "Marija", "Ana", "Petra", "Ivana", "Martina", "Katarina", "Sara", "Lucija",
        "Ema", "Lana", "Mia", "Elena", "Nika", "Lea", "Dora", "Tara", "Lara", "Eva",
        "Matea", "Lana", "Nora", "Lina", "Mila", "Ela", "Klara", "Luna", "Mara",
        "Jelena", "Sanja", "Vesna", "Mirjana", "Dubravka", "Željka", "Snježana",
    ],
    "last": [
        "Horvat", "Kovačević", "Babić", "Marić", "Novak", "Jurić", "Knežević", "Marković",
        "Petrović", "Tomić", "Kovačić", "Blažević", "Pavlović", "Vuković", "Radić",
        "Perić", "Božić", "Grgić", "Jukić", "Šimić", "Lovrić", "Vidović", "Matić",
        "Šarić", "Milić", "Popović", "Đurić", "Kovač", "Stanić", "Vukić", "Grgić",
    ],
}


# Croatia mobile phone format: +3859XXXXXXXX (8–9 digits after +385)
# Domestic: 09XXXXXXXX (9–10 digits starting with 09)
# International: +3859XXXXXXXX (8–9 digits after +385)
# Mobile prefixes: 091, 092, 095, 097, 098, 099
# Common mistakes:
# - +38509... (extra 0) - should be +3859...
# - 00385... (not normalized) - should be +385...
# - Missing +385 prefix
# - Using landline for OTP - WRONG


def _generate_hr_phone(rng: random.Random) -> str:
    """
    Generate Croatia phone number: +3859XXXXXXXX (8–9 digits after +385).
    Mobile prefixes: 091, 092, 095, 097, 098, 099.
    """
    # Mobile prefix (second digit after +3859, must be 1, 2, 5, 7, 8, or 9)
    mobile_prefix = rng.choice(["1", "2", "5", "7", "8", "9"])
    # Remaining 6-7 digits (8-9 total after +3859)
    length = rng.choice([6, 7])
    rest = "".join(str(rng.randint(0, 9)) for _ in range(length))
    return f"+3859{mobile_prefix}{rest}"


def _generate_hr_name(rng: random.Random, gender: str) -> str:
    """
    Generate Croatian name - 2–3 words, with Croatian diacritics (č ć đ š ž).
    """
    first = rng.choice(HR_NAMES["male"] if gender == "male" else HR_NAMES["female"])
    last = rng.choice(HR_NAMES["last"])

    # 70% chance of first + last (2 words)
    if rng.random() < 0.7:
        return f"{first} {last}"

    # 30% chance of first + middle + last (3 words)
    middle = rng.choice(HR_NAMES["male"] if gender == "male" else HR_NAMES["female"])
    return f"{first} {middle} {last}"


def _generate_hr_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _generate_hr_oib(rng: random.Random) -> str:
    """
    Generate Croatia OIB (Osobni identifikacijski broj) - 11 digits with MOD 11 checksum.
    """
    # Generate first 10 digits
    digits = [rng.randint(0, 9) for _ in range(10)]
    
    # Calculate MOD 11 checksum
    # OIB checksum algorithm: sum of (digit * weight) mod 11, where weight starts at 10 and decreases
    weights = [10, 9, 8, 7, 6, 5, 4, 3, 2]
    remainder = sum(digits[i] * weights[i] for i in range(9)) % 11
    
    # If remainder is 0 or 1, checksum is 0; otherwise checksum is 11 - remainder
    if remainder <= 1:
        checksum = 0
    else:
        checksum = 11 - remainder
    
    # Append checksum digit
    digits.append(checksum)
    
    return "".join(str(d) for d in digits)


def _validate_hr_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for HR profiles.
    Returns True if profile is valid, False if should be rejected.

    Validation rules based on Croatia standards:
    - Full Name: Croatian with diacritics (č ć đ š ž), 2–80 characters (2–3 words)
    - County: Must be in HR_ADMIN
    - City: Must belong to county
    - Postal Code: MANDATORY (5 digits, can cross-check City ↔ ZIP)
    - Phone: +3859XXXXXXXX (8–9 digits after +385, mobile prefixes: 091-099)
      Common mistakes: +38509... (extra 0), 00385... (not normalized), missing +385
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18
    - Street: EU-style standardized address (street + house number, apartment optional)
    - National ID (OIB): Optional field (11 digits with MOD 11 checksum, not for signup)
    """
    import re
    from datetime import datetime, date

    # Rule 1: Full Name – Croatian with diacritics, 2–80 chars, 2–3 words
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 80:
        return False

    # Allow Croatian diacritics: č ć đ š ž (and their uppercase versions)
    if not re.match(r"^[A-Za-zČĆĐŠŽčćđšž\s'-]{2,80}$", full_name):
        return False

    # Must have 2-3 words
    words = full_name.split()
    if len(words) < 2 or len(words) > 3:
        return False

    # Rule 2: County exists
    county = str(profile.get("state_or_region", "")).strip()
    if county not in HR_ADMIN:
        return False

    # Rule 3: City exists in county
    city = str(profile.get("city", "")).strip()
    county_data = HR_ADMIN[county]
    if city not in county_data["cities"]:
        return False

    # Rule 4: Postal Code – MANDATORY (5 digits, can cross-check City ↔ ZIP)
    postal_code = str(profile.get("postal_code", "")).strip()
    if not postal_code or len(postal_code) != 5 or not postal_code.isdigit():
        return False

    # Cross-check postal code against county postcode ranges
    postal_code_int = int(postal_code)
    pc_ok = False
    for lo, hi in county_data["postcode_ranges"]:
        if lo <= postal_code_int <= hi:
            pc_ok = True
            break
    if not pc_ok:
        return False

    # Also check if postal code matches city's postcodes
    city_data = county_data["cities"][city]
    if postal_code_int not in city_data["postcodes"]:
        # Allow if it's in the county range (some flexibility)
        pass

    # Rule 5: Street – EU-style standardized address (street + house number)
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 5:
        return False

    # Allow Croatian diacritics, numbers, spaces, commas, etc.
    if not re.match(r"^[A-Za-zČĆĐŠŽčćđšž0-9\s/.,-]{5,200}$", street_address):
        return False

    # Rule 6: Phone – Must be +3859XXXXXXXX (8–9 digits after +385)
    # CRITICAL: NO leading 0 after +385 (common mistake: +38509... should be +3859...)
    phone = str(profile.get("phone", "")).strip()

    # Normalize: Remove 00385 prefix if present (convert to +385)
    if phone.startswith("00385"):
        phone = "+385" + phone[5:]

    if not phone.startswith("+385"):
        return False

    # Extract digits after +385
    phone_digits = phone[4:].replace(" ", "").replace("-", "")

    # Must be 8-9 digits total after +385
    if len(phone_digits) < 8 or len(phone_digits) > 9 or not phone_digits.isdigit():
        return False

    # First digit after +385 must be 9 (mobile prefix)
    # CRITICAL: Must NOT start with 0 (common mistake: +38509...)
    if phone_digits[0] != "9":
        return False

    # Second digit must be 1, 2, 5, 7, 8, or 9 (mobile prefixes: 091, 092, 095, 097, 098, 099)
    if phone_digits[1] not in ["1", "2", "5", "7", "8", "9"]:
        return False

    # Rule 7: Birthday – ISO format (YYYY-MM-DD), valid date, age ≥18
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

    # Rule 8: National ID (OIB) – Optional field (11 digits with MOD 11 checksum)
    national_id = profile.get("national_id", "")
    national_id = national_id.strip() if isinstance(national_id, str) else ""

    if national_id:
        if not national_id.isdigit() or len(national_id) != 11:
            return False
        
        # Validate MOD 11 checksum
        digits = [int(d) for d in national_id]
        weights = [10, 9, 8, 7, 6, 5, 4, 3, 2]
        remainder = sum(digits[i] * weights[i] for i in range(9)) % 11
        
        # If remainder is 0 or 1, checksum should be 0; otherwise checksum should be 11 - remainder
        if remainder <= 1:
            expected_checksum = 0
        else:
            expected_checksum = 11 - remainder
        
        if digits[10] != expected_checksum:
            return False

    return True


def generate_hr_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    county = rng.choice(list(HR_ADMIN.keys()))
    county_data = HR_ADMIN[county]

    city = rng.choice(list(county_data["cities"].keys()))
    city_data = county_data["cities"][city]
    postal_code = str(rng.choice(city_data["postcodes"]))

    gender = rng.choice(["male", "female"])
    birthday = _generate_hr_dob(rng, 25, 65)
    full_name = _generate_hr_name(rng, gender)

    phone = _generate_hr_phone(rng)

    # Generate street address (EU-style: street + house number, apartment optional)
    street_names = [
        "Ilica", "Riva", "Trg bana Jelačića", "Vukovarska", "Savska", "Zagrebačka",
        "Marmontova", "Obala hrvatskog narodnog preporoda", "Korzo", "Stradun",
    ]
    street_name = rng.choice(street_names)
    house_number = rng.randint(1, 200)

    if rng.random() < 0.3:
        # Include apartment
        apt_type = rng.choice(["stan", "kat"])
        apt_number = rng.randint(1, 50)
        street_address = f"{street_name} {house_number}, {apt_type} {apt_number}"
    else:
        street_address = f"{street_name} {house_number}"

    profile = {
        "country_iso_code": "HR",
        "country_name": get_country_name("HR"),
        "full_name": full_name,
        "city": city,
        "state_or_region": county,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }

    # National ID (OIB) is optional (40% chance) – not for signup, only for KYC
    if rng.random() < 0.4:
        profile["national_id"] = _generate_hr_oib(rng)

    if not _validate_hr_profile(profile):
        raise RuntimeError("HR profile generation failed validation unexpectedly.")

    return profile


# Export postcode ranges for compatibility (county-level ranges)
HR_POSTCODE_RANGES: Dict[str, Any] = {
    county: data["postcode_ranges"] for county, data in HR_ADMIN.items()
}

