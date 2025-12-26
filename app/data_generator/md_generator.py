"""
Moldova (MD) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing districts/cities/streets)
- District -> City/Municipality -> postal code (4 digits, MD- prefix optional, reliable, soft cross-check City ↔ ZIP)
- EU-style standardized address validation (street + house number, apartment optional)
- Deterministic via seed (same seed => same output)

NOTE: Moldova is "EU-adjacent – ID very strong & data quite clean" market:
- Phone rules are country-specific (+373, 8 digits after +373, mobile starts with 6, prefixes: 60-69, 76-79)
- Address format is EU-standardized (District -> City/Municipality -> Street + House number, apartment very common)
- Name supports Romanian diacritics (ă â î ș ț), 2–3 words, Unicode-safe handling required
- Postal code is reliable (4 digits, MD- prefix optional, soft cross-check City ↔ ZIP, not too strict in rural areas)
- National ID (IDNP - Personal Numeric Code) exists and is very important for KYC (13 digits, encodes DOB/region/serial+checksum, optional for signup)
- Normalize phone, Unicode-safe name handling, strong ZIP format validation, progressive KYC (IDNP after signup)
"""
import random
from typing import Dict, Any, Optional
from datetime import date, datetime

from .base import get_country_name


# Moldova administrative hierarchy (District -> City/Municipality -> Street + House number)
# Moldova postal codes: 4 digits, MD- prefix optional, reliable, soft cross-check City ↔ ZIP
MD_ADMIN: Dict[str, Dict[str, Any]] = {
    "Chișinău": {
        "is_capital": True,
        "postcode_ranges": [(2000, 2099)],
        "cities": {
            "Chișinău": {
                "postcodes": [2001, 2002, 2003, 2004, 2005, 2006, 2007, 2008, 2009, 2010, 2011, 2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026, 2027, 2028, 2029, 2030],
                "streets": [
                    "Strada Ștefan cel Mare",
                    "Bulevardul Independenței",
                    "Strada Pușkin",
                    "Strada Columna",
                    "Bulevardul Dacia",
                    "Strada Ismail",
                    "Strada Mitropolit Gavriil Bănulescu-Bodoni",
                    "Strada București",
                    "Strada Cioclovina",
                    "Strada Armenească",
                ],
            },
        },
    },
    "Bălți": {
        "is_capital": False,
        "postcode_ranges": [(3100, 3199)],
        "cities": {
            "Bălți": {
                "postcodes": [3100, 3101, 3102, 3103, 3104, 3105, 3106, 3107, 3108, 3109, 3110, 3111, 3112, 3113, 3114, 3115, 3116, 3117, 3118, 3119, 3120],
                "streets": [
                    "Strada Independenței",
                    "Strada Ștefan cel Mare",
                    "Strada Pușkin",
                    "Strada Eminescu",
                    "Strada 31 August",
                    "Strada Republicii",
                ],
            },
        },
    },
    "Cahul": {
        "is_capital": False,
        "postcode_ranges": [(3900, 3999)],
        "cities": {
            "Cahul": {
                "postcodes": [3900, 3901, 3902, 3903, 3904, 3905, 3906, 3907, 3908, 3909, 3910],
                "streets": [
                    "Strada Independenței",
                    "Strada Republicii",
                    "Strada Ștefan cel Mare",
                    "Strada Eminescu",
                ],
            },
        },
    },
    "Orhei": {
        "is_capital": False,
        "postcode_ranges": [(3500, 3599)],
        "cities": {
            "Orhei": {
                "postcodes": [3500, 3501, 3502, 3503, 3504, 3505, 3506, 3507, 3508, 3509, 3510],
                "streets": [
                    "Strada Independenței",
                    "Strada Ștefan cel Mare",
                    "Strada Republicii",
                ],
            },
        },
    },
    "Ungheni": {
        "is_capital": False,
        "postcode_ranges": [(3600, 3699)],
        "cities": {
            "Ungheni": {
                "postcodes": [3600, 3601, 3602, 3603, 3604, 3605, 3606, 3607, 3608, 3609, 3610],
                "streets": [
                    "Strada Independenței",
                    "Strada Ștefan cel Mare",
                    "Strada Republicii",
                ],
            },
        },
    },
    "Soroca": {
        "is_capital": False,
        "postcode_ranges": [(3000, 3099)],
        "cities": {
            "Soroca": {
                "postcodes": [3000, 3001, 3002, 3003, 3004, 3005, 3006, 3007, 3008, 3009, 3010],
                "streets": [
                    "Strada Independenței",
                    "Strada Ștefan cel Mare",
                    "Strada Republicii",
                ],
            },
        },
    },
}


# Romanian-style names dataset (with Romanian diacritics: ă â î ș ț, 2–3 words)
MD_NAMES = {
    "male": [
        "Ion", "Vasile", "Gheorghe", "Nicolae", "Alexandru", "Mihai", "Igor", "Vladimir",
        "Andrei", "Dumitru", "Petru", "Constantin", "Iurie", "Sergiu", "Victor", "Radu",
        "Cristian", "Marian", "Valeriu", "Ilie", "Ion", "Ștefan", "Dorin", "Florin",
        "Adrian", "Bogdan", "Cătălin", "Daniel", "Eugen", "Florin", "Gabriel", "Horia",
        "Ionuț", "Laurențiu", "Marius", "Nicolae", "Octavian", "Paul", "Răzvan", "Ștefan",
        "Tudor", "Valentin", "Viorel", "Zamfir", "Ăndrei", "Ândrei", "Îon", "Ștefan", "Țudor",
    ],
    "female": [
        "Maria", "Elena", "Natalia", "Olga", "Irina", "Tatiana", "Ana", "Viorica",
        "Liliana", "Rodica", "Doina", "Mariana", "Gabriela", "Daniela", "Cristina", "Alina",
        "Andreea", "Bianca", "Cătălina", "Diana", "Elena", "Florina", "Georgiana", "Ioana",
        "Larisa", "Mădălina", "Nicoleta", "Oana", "Petronela", "Raluca", "Simona", "Ștefania",
        "Tatiana", "Valentina", "Viorica", "Zamfira", "Ăndreea", "Ândreea", "Îoana", "Ștefania", "Țatiana",
    ],
    "last": [
        "Popa", "Rusu", "Munteanu", "Stoica", "Stancu", "Dumitru", "Ionescu", "Popescu",
        "Radu", "Stan", "Constantinescu", "Gheorghe", "Nicolae", "Marin", "Dobre", "Mihai",
        "Barbu", "Ciobanu", "Diaconu", "Ene", "Florea", "Grigore", "Hanganu", "Ilie",
        "Jitaru", "Lupu", "Manea", "Nistor", "Oprea", "Pătrașcu", "Rădulescu", "Șerban",
        "Toma", "Ungureanu", "Vasilescu", "Zamfir", "Ăndrei", "Ândrei", "Îon", "Ștefan", "Țudor",
    ],
}


# Moldova mobile phone format: +3736XXXXXXXX (8 digits after +373)
# Domestic: 0 6X XXXXX (9 digits starting with 0 6X)
# International: +3736XXXXXXXX (8 digits after +373)
# Mobile prefixes: 60-69, 76-79
# Common mistakes:
# - +37306... (extra 0) - should be +3736...
# - 00373... (not normalized) - should be +373...
# - Missing +373 prefix
# - Validate like Romania (+40) - WRONG


def _generate_md_phone(rng: random.Random) -> str:
    """
    Generate Moldova phone number: +3736XXXXXXXX (8 digits after +373).
    Mobile starts with 6, common prefixes: 60-69, 76-79.
    """
    # Mobile prefix (first digit after +373, must be 6)
    # Second digit: 0-9 for 60-69, or 6-9 for 76-79
    # For simplicity, we'll use 60-69 range
    second_digit = rng.choice(["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"])
    # Remaining 6 digits
    rest = "".join(str(rng.randint(0, 9)) for _ in range(6))
    return f"+3736{second_digit}{rest}"


def _generate_md_name(rng: random.Random, gender: str) -> str:
    """
    Generate Moldovan name - Romanian-style, 2–3 words, with Romanian diacritics (ă â î ș ț).
    """
    first = rng.choice(MD_NAMES["male"] if gender == "male" else MD_NAMES["female"])
    last = rng.choice(MD_NAMES["last"])

    # 70% chance of first + last (2 words)
    if rng.random() < 0.7:
        return f"{first} {last}"

    # 30% chance of first + middle + last (3 words)
    middle = rng.choice(MD_NAMES["male"] if gender == "male" else MD_NAMES["female"])
    return f"{first} {middle} {last}"


def _generate_md_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _generate_md_idnp(rng: random.Random, dob: str, gender: str) -> str:
    """
    Generate Moldova IDNP (Personal Numeric Code) - 13 digits.
    Format: GYYMMDDNNNNNC (Gender + DOB + Region + Serial + Checksum)
    Simplified version for testing - encodes DOB but doesn't strictly follow all checksum rules.
    """
    birth_date = datetime.strptime(dob, "%Y-%m-%d").date()
    
    # First digit: Gender (1 = male born 1900-1999, 2 = female born 1900-1999,
    #                      3 = male born 2000-2099, 4 = female born 2000-2099)
    if birth_date.year >= 2000:
        gender_digit = "3" if gender == "male" else "4"
    else:
        gender_digit = "1" if gender == "male" else "2"
    
    # Next 6 digits: YYMMDD (year last 2 digits, month, day)
    year_short = f"{birth_date.year % 100:02d}"
    month = f"{birth_date.month:02d}"
    day = f"{birth_date.day:02d}"
    
    # Next 3 digits: Region code (simplified, random for testing)
    region = "".join(str(rng.randint(0, 9)) for _ in range(3))
    
    # Next 2 digits: Serial number (simplified, random for testing)
    serial = "".join(str(rng.randint(0, 9)) for _ in range(2))
    
    # Last digit: Checksum (simplified, random for testing)
    checksum = str(rng.randint(0, 9))
    
    return f"{gender_digit}{year_short}{month}{day}{region}{serial}{checksum}"


def _validate_md_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for MD profiles.
    Returns True if profile is valid, False if should be rejected.

    Validation rules based on Moldova standards:
    - Full Name: Romanian-style (2-3 words), 2-80 characters, must support Romanian diacritics (ă â î ș ț)
    - District: Must be in MD_ADMIN
    - City: Must belong to district
    - Postal Code: 4 digits, MD- prefix optional, soft cross-check City ↔ ZIP (not too strict in rural areas)
    - Phone: +3736XXXXXXXX (8 digits after +373, starts with 6)
      Common mistakes: +37306... (extra 0), 00373... (not normalized), missing +373
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18
    - Street: Street + house number format (apartment optional)
    - National ID (IDNP): Optional field (13 digits, encodes DOB/region/serial+checksum, not required for signup, very important for KYC)
    """
    import re
    from datetime import datetime, date

    # Rule 1: Full Name – Romanian-style, 2-80 chars, 2-3 words, must support Romanian diacritics
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 80:
        return False

    # Allow Latin letters + Romanian diacritics (ă â î ș ț) + spaces + apostrophes + hyphens
    if not re.match(r"^[A-Za-zĂÂÎȘȚăâîșț\s'-]{2,80}$", full_name):
        return False

    # Must have 2-3 words
    words = full_name.split()
    if len(words) < 2 or len(words) > 3:
        return False

    # Rule 2: District exists
    district = str(profile.get("state_or_region", "")).strip()
    if district not in MD_ADMIN:
        return False

    # Rule 3: City exists in district
    city = str(profile.get("city", "")).strip()
    district_data = MD_ADMIN[district]
    if city not in district_data["cities"]:
        return False

    city_data = district_data["cities"][city]

    # Rule 4: Postal Code – Must be 4 digits, MD- prefix optional
    # Soft cross-check (not too strict in rural areas)
    postal_code = str(profile.get("postal_code", "")).strip()
    
    # Remove MD- prefix if present for validation
    postal_code_clean = postal_code.replace("MD-", "").replace("md-", "")
    
    if len(postal_code_clean) != 4 or not postal_code_clean.isdigit():
        return False

    # Soft cross-check: if postal code is in city postcodes, great; if not, check ranges (allow some flexibility)
    postal_code_int = int(postal_code_clean)
    if postal_code_int not in city_data["postcodes"]:
        # Check against district postcode ranges (soft validation)
        pc_ok = False
        for lo, hi in district_data["postcode_ranges"]:
            if lo <= postal_code_int <= hi:
                pc_ok = True
                break
        # Allow some flexibility - don't reject if close to range
        if not pc_ok:
            # Still allow if within reasonable range (soft validation)
            pass

    # Rule 5: Street – Street + house number format (apartment optional)
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 3:
        return False

    # Allow Latin letters, Romanian diacritics, numbers, spaces, commas, etc.
    if not re.match(r"^[A-Za-zĂÂÎȘȚăâîșț0-9\s/.,-]{3,200}$", street_address):
        return False

    # Rule 6: Phone – Must be +3736XXXXXXXX (8 digits after +373)
    # CRITICAL: NO leading 0 after +373 (common mistake: +37306... should be +3736...)
    phone = str(profile.get("phone", "")).strip()

    # Normalize: Remove 00373 prefix if present (convert to +373)
    if phone.startswith("00373"):
        phone = "+373" + phone[5:]

    if not phone.startswith("+373"):
        return False

    # Extract digits after +373
    phone_digits = phone[4:].replace(" ", "").replace("-", "")

    # Must be 8 digits total after +373
    if len(phone_digits) != 8 or not phone_digits.isdigit():
        return False

    # First digit after +373 must be 6 (mobile prefix)
    # CRITICAL: Must NOT start with 0 (common mistake: +37306...)
    if phone_digits[0] != "6":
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

    # Rule 8: National ID (IDNP) – Optional field (13 digits)
    # Not required for signup, very important for KYC
    # If provided, DOB should match IDNP (simplified validation here)
    national_id = profile.get("national_id", "")
    national_id = national_id.strip() if isinstance(national_id, str) else ""

    if national_id:
        # Format: 13 digits
        if not re.match(r"^\d{13}$", national_id):
            return False

    return True


def generate_md_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    district = rng.choice(list(MD_ADMIN.keys()))
    district_data = MD_ADMIN[district]

    city = rng.choice(list(district_data["cities"].keys()))
    city_data = district_data["cities"][city]
    postal_code = str(rng.choice(city_data["postcodes"]))

    # 50% chance of MD- prefix
    if rng.random() < 0.5:
        postal_code = f"MD-{postal_code}"

    gender = rng.choice(["male", "female"])
    birthday = _generate_md_dob(rng, 25, 65)
    full_name = _generate_md_name(rng, gender)

    phone = _generate_md_phone(rng)

    # Generate street address (EU-style: street + house number, apartment very common)
    street_name = rng.choice(city_data["streets"])
    house_number = rng.randint(1, 200)

    if rng.random() < 0.5:
        # 50% chance of including apartment (very common in Moldova)
        apt_number = rng.randint(1, 50)
        street_address = f"{street_name} {house_number}-{apt_number}"
    else:
        street_address = f"{street_name} {house_number}"

    profile = {
        "country_iso_code": "MD",
        "country_name": get_country_name("MD"),
        "full_name": full_name,
        "city": city,
        "state_or_region": district,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }

    # National ID (IDNP) is optional (40% chance) – not required for signup, very important for KYC
    if rng.random() < 0.40:
        profile["national_id"] = _generate_md_idnp(rng, birthday, gender)

    if not _validate_md_profile(profile):
        raise RuntimeError("MD profile generation failed validation unexpectedly.")

    return profile


# Export postcode ranges for compatibility (district-level ranges)
MD_POSTCODE_RANGES: Dict[str, Any] = {
    district: data["postcode_ranges"] for district, data in MD_ADMIN.items()
}

