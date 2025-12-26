"""
Latvia (LV) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing municipalities/cities/streets)
- Municipality -> City -> postal code (4 digits, LV- prefix optional, reliable, can cross-check City ↔ ZIP)
- EU-style standardized address validation (street + house number, apartment optional)
- Deterministic via seed (same seed => same output)

NOTE: Latvia is "EU/Baltic – data clean & ID strong" market:
- Phone rules are country-specific (+371, 8 digits after +371, mobile starts with 2, prefixes: 21-29)
- Address format is EU-standardized (Municipality -> City/Town -> Street + House number, apartment very common)
- Name supports Latvian diacritics (ā č ē ģ ī ķ ļ ņ š ū ž), 2–3 words, Unicode-safe handling required
- Postal code is reliable (4 digits, LV- prefix optional, can cross-check City ↔ ZIP)
- National ID (Personal Code - Personas kods) exists and is very important for KYC (11 digits or DDMMYY-XXXXX format, encodes DOB/serial+checksum, optional for signup)
- Strong ZIP validation, Unicode-safe name handling, normalize phone strictly, progressive KYC (Personal Code after signup)
"""
import random
from typing import Dict, Any, Optional
from datetime import date, datetime

from .base import get_country_name


# Latvia administrative hierarchy (Municipality -> City/Town -> Street + House number)
# Latvia postal codes: 4 digits, LV- prefix optional, reliable, can cross-check City ↔ ZIP
LV_ADMIN: Dict[str, Dict[str, Any]] = {
    "Rīga": {
        "is_capital": True,
        "postcode_ranges": [(1000, 1999)],
        "cities": {
            "Rīga": {
                "postcodes": [1010, 1011, 1012, 1013, 1014, 1015, 1016, 1017, 1018, 1019, 1020, 1021, 1022, 1023, 1024, 1025, 1026, 1027, 1028, 1029, 1030, 1031, 1032, 1033, 1034, 1035, 1036, 1037, 1038, 1039, 1040, 1041, 1042, 1043, 1044, 1045, 1046, 1047, 1048, 1049, 1050, 1051, 1052, 1053, 1054, 1055, 1056, 1057, 1058, 1059],
                "streets": [
                    "Brīvības iela",
                    "Krišjāņa Valdemāra iela",
                    "Elizabetes iela",
                    "Aspazijas bulvāris",
                    "Raiņa bulvāris",
                    "K. Barona iela",
                    "Lāčplēša iela",
                    "Dzirnavu iela",
                    "Miera iela",
                    "Tērbatas iela",
                ],
            },
        },
    },
    "Jelgava": {
        "is_capital": False,
        "postcode_ranges": [(3000, 3999)],
        "cities": {
            "Jelgava": {
                "postcodes": [3001, 3002, 3003, 3004, 3005, 3006, 3007, 3008, 3009, 3010, 3011, 3012, 3013, 3014, 3015, 3016, 3017, 3018, 3019, 3020],
                "streets": [
                    "Lielā iela",
                    "Akadēmijas iela",
                    "Pasta iela",
                    "Driksas iela",
                    "Raiņa iela",
                    "Dobeles iela",
                    "Jāņa iela",
                    "Pils iela",
                ],
            },
        },
    },
    "Liepāja": {
        "is_capital": False,
        "postcode_ranges": [(3400, 3499)],
        "cities": {
            "Liepāja": {
                "postcodes": [3401, 3402, 3403, 3404, 3405, 3406, 3407, 3408, 3409, 3410, 3411, 3412, 3413, 3414, 3415, 3416, 3417, 3418, 3419, 3420],
                "streets": [
                    "Lielā iela",
                    "Kūrmājas prospekts",
                    "Raiņa iela",
                    "Kuršu iela",
                    "Rožu iela",
                    "Peldu iela",
                    "Zivju iela",
                    "Tirgus iela",
                ],
            },
        },
    },
    "Daugavpils": {
        "is_capital": False,
        "postcode_ranges": [(5400, 5499)],
        "cities": {
            "Daugavpils": {
                "postcodes": [5401, 5402, 5403, 5404, 5405, 5406, 5407, 5408, 5409, 5410, 5411, 5412, 5413, 5414, 5415, 5416, 5417, 5418, 5419, 5420],
                "streets": [
                    "Rīgas iela",
                    "Saules iela",
                    "Vienības iela",
                    "Lāčplēša iela",
                    "18. novembra iela",
                    "Cietokšņa iela",
                    "Maskavas iela",
                ],
            },
        },
    },
    "Ventspils": {
        "is_capital": False,
        "postcode_ranges": [(3600, 3699)],
        "cities": {
            "Ventspils": {
                "postcodes": [3601, 3602, 3603, 3604, 3605, 3606, 3607, 3608, 3609, 3610, 3611, 3612, 3613, 3614, 3615, 3616, 3617, 3618, 3619, 3620],
                "streets": [
                    "Lielā iela",
                    "Ostas iela",
                    "Dārzu iela",
                    "Jūras iela",
                    "Pils iela",
                    "Tirgus iela",
                ],
            },
        },
    },
}


# Latvian names dataset (with Latvian diacritics: ā č ē ģ ī ķ ļ ņ š ū ž, 2–3 words)
LV_NAMES = {
    "male": [
        "Jānis", "Pēteris", "Andris", "Juris", "Māris", "Aivars", "Guntis", "Valdis",
        "Mārtiņš", "Edgars", "Rihards", "Kristaps", "Artūrs", "Toms", "Emīls", "Markuss",
        "Roberts", "Dāvis", "Kārlis", "Aleksandrs", "Daniels", "Matīss", "Nikolajs", "Rūdolfs",
        "Eduards", "Gustavs", "Henrijs", "Igors", "Jāzeps", "Krišjānis", "Lauris", "Mārcis",
        "Nils", "Oskars", "Pāvils", "Ralfs", "Sandis", "Tālis", "Uldis", "Viesturs",
        "Āris", "Česlavs", "Ēriks", "Ģirts", "Īris", "Ķirils", "Ļubomirs", "Ņikita",
    ],
    "female": [
        "Anna", "Marija", "Inese", "Līga", "Dace", "Ilze", "Aija", "Liene",
        "Elīna", "Emīlija", "Gabriela", "Katrīna", "Laura", "Madara", "Natālija", "Paula",
        "Ruta", "Sandra", "Tatjana", "Una", "Viktorija", "Zane", "Anete", "Baiba",
        "Dārta", "Elīza", "Ginta", "Ieva", "Jana", "Kristīne", "Līga", "Māra",
        "Nora", "Olga", "Pēterīne", "Rasma", "Sintija", "Tereze", "Ulla", "Vita",
        "Ārija", "Česlava", "Ērika", "Ģinta", "Īrisa", "Ķirila", "Ļubova", "Ņikita",
        "Šarlote", "Ūna", "Žanete",
    ],
    "last": [
        "Bērziņš", "Kalniņš", "Ozoliņš", "Liepiņš", "Pētersons", "Ozols", "Jansons", "Krastiņš",
        "Vītols", "Zariņš", "Krūmiņš", "Lapiņš", "Meiers", "Šmits", "Kuzmins", "Novikovs",
        "Ivanovs", "Petrovs", "Sokolovs", "Volkovs", "Popovs", "Semenovs", "Lebedevs", "Kozlovs",
        "Morozovs", "Fedorovs", "Mihailovs", "Pavlovs", "Aleksandrovs", "Orlovs", "Romanovs", "Smirnovs",
        "Āboliņš", "Čakars", "Ērglis", "Ģērmanis", "Īvāns", "Ķirsis", "Ļubimovs", "Ņikiforovs",
        "Šmits", "Ūdris", "Žukovskis",
    ],
}


# Latvia mobile phone format: +3712XXXXXXXX (8 digits after +371)
# Domestic: 2XXXXXXXX (9 digits starting with 2)
# International: +3712XXXXXXXX (8 digits after +371)
# Mobile prefixes: 21-29
# Common mistakes:
# - +37102... (extra 0) - should be +3712...
# - 00371... (not normalized) - should be +371...
# - Missing +371 prefix
# - Validate like Lithuania (+370) - WRONG


def _generate_lv_phone(rng: random.Random) -> str:
    """
    Generate Latvia phone number: +3712XXXXXXXX (8 digits after +371).
    Mobile starts with 2, common prefixes: 21-29.
    """
    # Mobile prefix (first digit after +371, must be 2)
    # Second digit: 1-9 (common prefixes: 21-29)
    second_digit = rng.choice(["1", "2", "3", "4", "5", "6", "7", "8", "9"])
    # Remaining 6 digits
    rest = "".join(str(rng.randint(0, 9)) for _ in range(6))
    return f"+3712{second_digit}{rest}"


def _generate_lv_name(rng: random.Random, gender: str) -> str:
    """
    Generate Latvian name - 2–3 words, with Latvian diacritics (ā č ē ģ ī ķ ļ ņ š ū ž).
    """
    first = rng.choice(LV_NAMES["male"] if gender == "male" else LV_NAMES["female"])
    last = rng.choice(LV_NAMES["last"])

    # 70% chance of first + last (2 words)
    if rng.random() < 0.7:
        return f"{first} {last}"

    # 30% chance of first + middle + last (3 words)
    middle = rng.choice(LV_NAMES["male"] if gender == "male" else LV_NAMES["female"])
    return f"{first} {middle} {last}"


def _generate_lv_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _generate_lv_personal_code(rng: random.Random, dob: str, use_old_format: bool = False) -> str:
    """
    Generate Latvia Personal Code (Personas kods) - 11 digits or DDMMYY-XXXXX format.
    Format modern: XXXXXXXXXXX (11 digits)
    Format old: DDMMYY-XXXXX (with dash)
    Simplified version for testing - encodes DOB but doesn't strictly follow all checksum rules.
    """
    birth_date = datetime.strptime(dob, "%Y-%m-%d").date()
    
    if use_old_format:
        # Old format: DDMMYY-XXXXX
        day = f"{birth_date.day:02d}"
        month = f"{birth_date.month:02d}"
        year_short = f"{birth_date.year % 100:02d}"
        serial = "".join(str(rng.randint(0, 9)) for _ in range(5))
        return f"{day}{month}{year_short}-{serial}"
    else:
        # Modern format: 11 digits
        # First 6 digits: DDMMYY (day, month, year last 2 digits)
        day = f"{birth_date.day:02d}"
        month = f"{birth_date.month:02d}"
        year_short = f"{birth_date.year % 100:02d}"
        
        # Next 3 digits: Serial number (simplified, random for testing)
        serial = "".join(str(rng.randint(0, 9)) for _ in range(3))
        
        # Last 2 digits: Checksum (simplified, random for testing)
        checksum = "".join(str(rng.randint(0, 9)) for _ in range(2))
        
        return f"{day}{month}{year_short}{serial}{checksum}"


def _validate_lv_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for LV profiles.
    Returns True if profile is valid, False if should be rejected.

    Validation rules based on Latvia standards:
    - Full Name: Latvian (2-3 words), 2-80 characters, must support Latvian diacritics (ā č ē ģ ī ķ ļ ņ š ū ž)
    - Municipality: Must be in LV_ADMIN
    - City: Must belong to municipality
    - Postal Code: 4 digits, LV- prefix optional, must be within city postcode ranges (cross-check City ↔ ZIP)
    - Phone: +3712XXXXXXXX (8 digits after +371, starts with 2)
      Common mistakes: +37102... (extra 0), 00371... (not normalized), missing +371
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18
    - Street: Street + house number format (apartment optional)
    - National ID (Personal Code): Optional field (11 digits or DDMMYY-XXXXX format, encodes DOB/serial+checksum, not required for signup, very important for KYC)
    """
    import re
    from datetime import datetime, date

    # Rule 1: Full Name – Latvian, 2-80 chars, 2-3 words, must support Latvian diacritics
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 80:
        return False

    # Allow Latin letters + Latvian diacritics (ā č ē ģ ī ķ ļ ņ š ū ž) + spaces + apostrophes + hyphens
    if not re.match(r"^[A-Za-zĀČĒĢĪĶĻŅŠŪŽāčēģīķļņšūž\s'-]{2,80}$", full_name):
        return False

    # Must have 2-3 words
    words = full_name.split()
    if len(words) < 2 or len(words) > 3:
        return False

    # Rule 2: Municipality exists
    municipality = str(profile.get("state_or_region", "")).strip()
    if municipality not in LV_ADMIN:
        return False

    # Rule 3: City exists in municipality
    city = str(profile.get("city", "")).strip()
    municipality_data = LV_ADMIN[municipality]
    if city not in municipality_data["cities"]:
        return False

    city_data = municipality_data["cities"][city]

    # Rule 4: Postal Code – Must be 4 digits, LV- prefix optional
    postal_code = str(profile.get("postal_code", "")).strip()
    
    # Remove LV- prefix if present for validation
    postal_code_clean = postal_code.replace("LV-", "").replace("lv-", "")
    
    if len(postal_code_clean) != 4 or not postal_code_clean.isdigit():
        return False

    # Cross-check postal code against city postcodes
    postal_code_int = int(postal_code_clean)
    if postal_code_int not in city_data["postcodes"]:
        # Also check against municipality postcode ranges
        pc_ok = False
        for lo, hi in municipality_data["postcode_ranges"]:
            if lo <= postal_code_int <= hi:
                pc_ok = True
                break
        if not pc_ok:
            return False

    # Rule 5: Street – Street + house number format (apartment optional)
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 3:
        return False

    # Allow Latin letters, Latvian diacritics, numbers, spaces, commas, etc.
    if not re.match(r"^[A-Za-zĀČĒĢĪĶĻŅŠŪŽāčēģīķļņšūž0-9\s/.,-]{3,200}$", street_address):
        return False

    # Rule 6: Phone – Must be +3712XXXXXXXX (8 digits after +371)
    # CRITICAL: NO leading 0 after +371 (common mistake: +37102... should be +3712...)
    phone = str(profile.get("phone", "")).strip()

    # Normalize: Remove 00371 prefix if present (convert to +371)
    if phone.startswith("00371"):
        phone = "+371" + phone[5:]

    if not phone.startswith("+371"):
        return False

    # Extract digits after +371
    phone_digits = phone[4:].replace(" ", "").replace("-", "")

    # Must be 8 digits total after +371
    if len(phone_digits) != 8 or not phone_digits.isdigit():
        return False

    # First digit after +371 must be 2 (mobile prefix)
    # CRITICAL: Must NOT start with 0 (common mistake: +37102...)
    if phone_digits[0] != "2":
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

    # Rule 8: National ID (Personal Code) – Optional field (11 digits or DDMMYY-XXXXX format)
    # Not required for signup, very important for KYC
    # If provided, DOB should match Personal Code (simplified validation here)
    national_id = profile.get("national_id", "")
    national_id = national_id.strip() if isinstance(national_id, str) else ""

    if national_id:
        # Format: 11 digits (modern) or DDMMYY-XXXXX (old format)
        if not re.match(r"^(\d{11}|\d{6}-\d{5})$", national_id):
            return False

    return True


def generate_lv_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    municipality = rng.choice(list(LV_ADMIN.keys()))
    municipality_data = LV_ADMIN[municipality]

    city = rng.choice(list(municipality_data["cities"].keys()))
    city_data = municipality_data["cities"][city]
    postal_code = str(rng.choice(city_data["postcodes"]))

    # 50% chance of LV- prefix
    if rng.random() < 0.5:
        postal_code = f"LV-{postal_code}"

    gender = rng.choice(["male", "female"])
    birthday = _generate_lv_dob(rng, 25, 65)
    full_name = _generate_lv_name(rng, gender)

    phone = _generate_lv_phone(rng)

    # Generate street address (EU-style: street + house number, apartment very common)
    street_name = rng.choice(city_data["streets"])
    house_number = rng.randint(1, 200)

    if rng.random() < 0.5:
        # 50% chance of including apartment (very common in Latvia)
        apt_number = rng.randint(1, 50)
        street_address = f"{street_name} {house_number}-{apt_number}"
    else:
        street_address = f"{street_name} {house_number}"

    profile = {
        "country_iso_code": "LV",
        "country_name": get_country_name("LV"),
        "full_name": full_name,
        "city": city,
        "state_or_region": municipality,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }

    # National ID (Personal Code) is optional (40% chance) – not required for signup, very important for KYC
    if rng.random() < 0.40:
        # 70% chance modern format (11 digits), 30% chance old format (DDMMYY-XXXXX)
        use_old_format = rng.random() < 0.30
        profile["national_id"] = _generate_lv_personal_code(rng, birthday, use_old_format)

    if not _validate_lv_profile(profile):
        raise RuntimeError("LV profile generation failed validation unexpectedly.")

    return profile


# Export postcode ranges for compatibility (municipality-level ranges)
LV_POSTCODE_RANGES: Dict[str, Any] = {
    municipality: data["postcode_ranges"] for municipality, data in LV_ADMIN.items()
}

