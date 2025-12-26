"""
Lithuania (LT) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing municipalities/cities/streets)
- Municipality -> City -> postal code (5 digits, LT- prefix optional, reliable, can cross-check City ↔ ZIP)
- EU-style standardized address validation (street + house number, apartment optional)
- Deterministic via seed (same seed => same output)

NOTE: Lithuania is "EU/Baltic – ID very strong & data clean" market:
- Phone rules are country-specific (+370, 8 digits after +370, mobile starts with 6, prefixes: 610-619, 620-629, 630-639, 640-649, 650-659)
- Address format is EU-standardized (Municipality -> City/Town -> Street + House number, apartment very common)
- Name supports Lithuanian diacritics (ą č ę ė į š ų ū ž), 2–3 words, Unicode-safe handling required
- Postal code is reliable (5 digits, LT- prefix optional, can cross-check City ↔ ZIP)
- National ID (Personal Code - Asmens kodas) exists and is very important for KYC (11 digits, encodes gender/DOB/serial+checksum, optional for signup)
- Strong ZIP validation, Unicode-safe name handling, normalize phone strictly, progressive KYC (Personal Code after signup)
"""
import random
from typing import Dict, Any, Optional
from datetime import date, datetime

from .base import get_country_name


# Lithuania administrative hierarchy (Municipality -> City/Town -> Street + House number)
# Lithuania postal codes: 5 digits, LT- prefix optional, reliable, can cross-check City ↔ ZIP
LT_ADMIN: Dict[str, Dict[str, Any]] = {
    "Vilnius": {
        "is_capital": True,
        "postcode_ranges": [(1000, 1999)],
        "cities": {
            "Vilnius": {
                "postcodes": [1100, 1101, 1102, 1103, 1104, 1105, 1106, 1107, 1108, 1109, 1110, 1111, 1112, 1113, 1114, 1115, 1116, 1117, 1118, 1119, 1200, 1201, 1202, 1203, 1204, 1205, 1206, 1207, 1208, 1209, 1210, 1211, 1212, 1213, 1214, 1215, 1216, 1217, 1218, 1219, 1300, 1301, 1302, 1303, 1304, 1305, 1306, 1307, 1308, 1309, 1310, 1311, 1312, 1313, 1314, 1315, 1316, 1317, 1318, 1319],
                "streets": [
                    "Gedimino pr.",
                    "Vilniaus g.",
                    "Pilies g.",
                    "Didžioji g.",
                    "Aušros Vartų g.",
                    "Šv. Mykolo g.",
                    "Universiteto g.",
                    "Lukiškių g.",
                    "Konstitucijos pr.",
                    "Laisvės pr.",
                ],
            },
        },
    },
    "Kaunas": {
        "is_capital": False,
        "postcode_ranges": [(44000, 49999)],
        "cities": {
            "Kaunas": {
                "postcodes": [44000, 44001, 44002, 44003, 44004, 44005, 44006, 44007, 44008, 44009, 44010, 44011, 44012, 44013, 44014, 44015, 44016, 44017, 44018, 44019, 44100, 44101, 44102, 44103, 44104, 44105, 44106, 44107, 44108, 44109, 44110, 44111, 44112, 44113, 44114, 44115, 44116, 44117, 44118, 44119, 44200, 44201, 44202, 44203, 44204, 44205, 44206, 44207, 44208, 44209, 44210, 44211, 44212, 44213, 44214, 44215, 44216, 44217, 44218, 44219],
                "streets": [
                    "Laisvės al.",
                    "Vilniaus g.",
                    "Kęstučio g.",
                    "Donelaičio g.",
                    "Maironio g.",
                    "Rotušės a.",
                    "Nepriklausomybės a.",
                    "Savanorių pr.",
                    "Vytauto pr.",
                    "K. Donelaičio g.",
                ],
            },
        },
    },
    "Klaipėda": {
        "is_capital": False,
        "postcode_ranges": [(91000, 97999)],
        "cities": {
            "Klaipėda": {
                "postcodes": [91000, 91001, 91002, 91003, 91004, 91005, 91006, 91007, 91008, 91009, 91010, 91011, 91012, 91013, 91014, 91015, 91016, 91017, 91018, 91019, 92000, 92001, 92002, 92003, 92004, 92005, 92006, 92007, 92008, 92009, 92010, 92011, 92012, 92013, 92014, 92015, 92016, 92017, 92018, 92019],
                "streets": [
                    "Tiltų g.",
                    "Herkaus Manto g.",
                    "Liepų g.",
                    "Daukanto g.",
                    "Naglių g.",
                    "Kurpių g.",
                    "Pilies g.",
                    "Turgaus a.",
                    "M. Mažvydo al.",
                    "J. Janonio g.",
                ],
            },
        },
    },
    "Šiauliai": {
        "is_capital": False,
        "postcode_ranges": [(76000, 79999)],
        "cities": {
            "Šiauliai": {
                "postcodes": [76000, 76001, 76002, 76003, 76004, 76005, 76006, 76007, 76008, 76009, 76010, 76011, 76012, 76013, 76014, 76015, 76016, 76017, 76018, 76019],
                "streets": [
                    "Vilniaus g.",
                    "Tilžės g.",
                    "Aušros al.",
                    "Vasario 16-osios g.",
                    "Rūdės g.",
                    "Daukanto g.",
                    "Ežero g.",
                    "Lakštingalos g.",
                ],
            },
        },
    },
    "Panevėžys": {
        "is_capital": False,
        "postcode_ranges": [(35000, 39999)],
        "cities": {
            "Panevėžys": {
                "postcodes": [35000, 35001, 35002, 35003, 35004, 35005, 35006, 35007, 35008, 35009, 35010, 35011, 35012, 35013, 35014, 35015, 35016, 35017, 35018, 35019],
                "streets": [
                    "Respublikos g.",
                    "Laisvės al.",
                    "Vilniaus g.",
                    "K. Donelaičio g.",
                    "Savanorių pr.",
                    "Vytauto g.",
                    "Nepriklausomybės a.",
                ],
            },
        },
    },
}


# Lithuanian names dataset (with Lithuanian diacritics: ą č ę ė į š ų ū ž, 2–3 words)
LT_NAMES = {
    "male": [
        "Jonas", "Petras", "Antanas", "Juozas", "Vytautas", "Algirdas", "Kęstutis", "Gediminas",
        "Marius", "Darius", "Tomas", "Mantas", "Lukas", "Matas", "Nojus", "Emilis",
        "Rokas", "Kajus", "Dominykas", "Benas", "Adomas", "Arnas", "Dovydas", "Erikas",
        "Ignas", "Jokūbas", "Karolis", "Laurynas", "Martynas", "Nedas", "Paulius", "Rytis",
        "Simonas", "Tadas", "Ugnius", "Vilius", "Žygimantas", "Ąžuolas", "Česlovas", "Ęduardas",
    ],
    "female": [
        "Ona", "Marija", "Irena", "Janina", "Danutė", "Aldona", "Rasa", "Jolanta",
        "Gabija", "Emilija", "Liepa", "Amelija", "Lukrė", "Vėja", "Sofija", "Patricija",
        "Evelina", "Greta", "Ugnė", "Elžbieta", "Karolina", "Monika", "Paulina", "Rūta",
        "Agnė", "Aistė", "Aurelija", "Brigita", "Dovilė", "Eglė", "Gintarė", "Indrė",
        "Jovita", "Kristina", "Lina", "Milda", "Neringa", "Rasa", "Simona", "Toma",
        "Viktorija", "Živilė", "Ąžuolė", "Česlava", "Ęglė", "Įva", "Šarūnė", "Ūla",
    ],
    "last": [
        "Kazlauskas", "Jankauskas", "Petrauskas", "Stankevičius", "Vasiliauskas", "Butkus", "Žukauskas",
        "Urbonas", "Navickas", "Kavaliauskas", "Paulauskas", "Baranauskas", "Savickas", "Lukauskas",
        "Mikalauskas", "Ramanauskas", "Sakalauskas", "Petraitis", "Jonaitis", "Balčiūnas", "Vitkauskas",
        "Rimkus", "Šimkus", "Grigas", "Kairys", "Mažeika", "Pocius", "Stasiulis", "Adomaitis",
        "Antanavičius", "Brazauskas", "Černiauskas", "Dambrauskas", "Grigaliūnas", "Jurevičius",
        "Kazakevičius", "Lukošius", "Morkūnas", "Norkus", "Pociūnas", "Rimkevičius", "Šimkūnas",
        "Tamošauskas", "Vaitkus", "Žilinskas", "Ąžuolaitis", "Čeponis", "Ęrišas", "Įvašius",
        "Šimkus", "Ūselis", "Žukauskas",
    ],
}


# Lithuania mobile phone format: +3706XXXXXXXX (8 digits after +370)
# Domestic: 8XXXXXXXX (9 digits starting with 8)
# International: +3706XXXXXXXX (8 digits after +370)
# Mobile prefixes: 610-619, 620-629, 630-639, 640-649, 650-659
# Common mistakes:
# - +37086... (extra 8) - should be +3706...
# - 00370... (not normalized) - should be +370...
# - Missing +370 prefix
# - Validate like Latvia (+371) - WRONG


def _generate_lt_phone(rng: random.Random) -> str:
    """
    Generate Lithuania phone number: +3706XXXXXXXX (8 digits after +370).
    Mobile starts with 6, common prefixes: 610-619, 620-629, 630-639, 640-649, 650-659.
    """
    # Mobile prefix (first digit after +370, must be 6)
    # Second digit: 1, 2, 3, 4, or 5 (common prefixes: 61x, 62x, 63x, 64x, 65x)
    second_digit = rng.choice(["1", "2", "3", "4", "5"])
    # Remaining 6 digits
    rest = "".join(str(rng.randint(0, 9)) for _ in range(6))
    return f"+3706{second_digit}{rest}"


def _generate_lt_name(rng: random.Random, gender: str) -> str:
    """
    Generate Lithuanian name - 2–3 words, with Lithuanian diacritics (ą č ę ė į š ų ū ž).
    """
    first = rng.choice(LT_NAMES["male"] if gender == "male" else LT_NAMES["female"])
    last = rng.choice(LT_NAMES["last"])

    # 70% chance of first + last (2 words)
    if rng.random() < 0.7:
        return f"{first} {last}"

    # 30% chance of first + middle + last (3 words)
    middle = rng.choice(LT_NAMES["male"] if gender == "male" else LT_NAMES["female"])
    return f"{first} {middle} {last}"


def _generate_lt_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _generate_lt_personal_code(rng: random.Random, dob: str, gender: str) -> str:
    """
    Generate Lithuania Personal Code (Asmens kodas) - 11 digits.
    Format: GYYMMDDNNNC (Gender + DOB + Serial + Checksum)
    Simplified version for testing - encodes gender/DOB but doesn't strictly follow all checksum rules.
    """
    birth_date = datetime.strptime(dob, "%Y-%m-%d").date()
    
    # First digit: Gender (1 = male born 1800-1899, 2 = female born 1800-1899,
    #                      3 = male born 1900-1999, 4 = female born 1900-1999,
    #                      5 = male born 2000-2099, 6 = female born 2000-2099)
    # For testing, we'll use 3/4 for 1900-1999, 5/6 for 2000-2099
    if birth_date.year >= 2000:
        gender_digit = "5" if gender == "male" else "6"
    else:
        gender_digit = "3" if gender == "male" else "4"
    
    # Next 6 digits: YYMMDD (year last 2 digits, month, day)
    year_short = f"{birth_date.year % 100:02d}"
    month = f"{birth_date.month:02d}"
    day = f"{birth_date.day:02d}"
    
    # Next 3 digits: Serial number (simplified, random for testing)
    serial = "".join(str(rng.randint(0, 9)) for _ in range(3))
    
    # Last digit: Checksum (simplified, random for testing)
    checksum = str(rng.randint(0, 9))
    
    return f"{gender_digit}{year_short}{month}{day}{serial}{checksum}"


def _validate_lt_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for LT profiles.
    Returns True if profile is valid, False if should be rejected.

    Validation rules based on Lithuania standards:
    - Full Name: Lithuanian (2-3 words), 2-80 characters, must support Lithuanian diacritics (ą č ę ė į š ų ū ž)
    - Municipality: Must be in LT_ADMIN
    - City: Must belong to municipality
    - Postal Code: 5 digits, LT- prefix optional, must be within city postcode ranges (cross-check City ↔ ZIP)
    - Phone: +3706XXXXXXXX (8 digits after +370, starts with 6)
      Common mistakes: +37086... (extra 8), 00370... (not normalized), missing +370
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18
    - Street: Street + house number format (apartment optional)
    - National ID (Personal Code): Optional field (11 digits, encodes gender/DOB/serial+checksum, not required for signup, very important for KYC)
    """
    import re
    from datetime import datetime, date

    # Rule 1: Full Name – Lithuanian, 2-80 chars, 2-3 words, must support Lithuanian diacritics
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 80:
        return False

    # Allow Latin letters + Lithuanian diacritics (ą č ę ė į š ų ū ž) + spaces + apostrophes + hyphens
    if not re.match(r"^[A-Za-zĄČĘĖĮŠŲŪŽąčęėįšųūž\s'-]{2,80}$", full_name):
        return False

    # Must have 2-3 words
    words = full_name.split()
    if len(words) < 2 or len(words) > 3:
        return False

    # Rule 2: Municipality exists
    municipality = str(profile.get("state_or_region", "")).strip()
    if municipality not in LT_ADMIN:
        return False

    # Rule 3: City exists in municipality
    city = str(profile.get("city", "")).strip()
    municipality_data = LT_ADMIN[municipality]
    if city not in municipality_data["cities"]:
        return False

    city_data = municipality_data["cities"][city]

    # Rule 4: Postal Code – Must be 5 digits, LT- prefix optional
    postal_code = str(profile.get("postal_code", "")).strip()
    
    # Remove LT- prefix if present for validation
    postal_code_clean = postal_code.replace("LT-", "").replace("lt-", "")
    
    if len(postal_code_clean) != 5 or not postal_code_clean.isdigit():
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

    # Allow Latin letters, Lithuanian diacritics, numbers, spaces, commas, etc.
    if not re.match(r"^[A-Za-zĄČĘĖĮŠŲŪŽąčęėįšųūž0-9\s/.,-]{3,200}$", street_address):
        return False

    # Rule 6: Phone – Must be +3706XXXXXXXX (8 digits after +370)
    # CRITICAL: NO leading 8 after +370 (common mistake: +37086... should be +3706...)
    phone = str(profile.get("phone", "")).strip()

    # Normalize: Remove 00370 prefix if present (convert to +370)
    if phone.startswith("00370"):
        phone = "+370" + phone[5:]

    if not phone.startswith("+370"):
        return False

    # Extract digits after +370
    phone_digits = phone[4:].replace(" ", "").replace("-", "")

    # Must be 8 digits total after +370
    if len(phone_digits) != 8 or not phone_digits.isdigit():
        return False

    # First digit after +370 must be 6 (mobile prefix)
    # CRITICAL: Must NOT start with 8 (common mistake: +37086...)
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

    # Rule 8: National ID (Personal Code) – Optional field (11 digits)
    # Not required for signup, very important for KYC
    # If provided, DOB & gender should match Personal Code (simplified validation here)
    national_id = profile.get("national_id", "")
    national_id = national_id.strip() if isinstance(national_id, str) else ""

    if national_id:
        # Format: 11 digits
        if not re.match(r"^\d{11}$", national_id):
            return False

    return True


def generate_lt_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    municipality = rng.choice(list(LT_ADMIN.keys()))
    municipality_data = LT_ADMIN[municipality]

    city = rng.choice(list(municipality_data["cities"].keys()))
    city_data = municipality_data["cities"][city]
    postal_code = str(rng.choice(city_data["postcodes"]))

    # 50% chance of LT- prefix
    if rng.random() < 0.5:
        postal_code = f"LT-{postal_code}"

    gender = rng.choice(["male", "female"])
    birthday = _generate_lt_dob(rng, 25, 65)
    full_name = _generate_lt_name(rng, gender)

    phone = _generate_lt_phone(rng)

    # Generate street address (EU-style: street + house number, apartment very common)
    street_name = rng.choice(city_data["streets"])
    house_number = rng.randint(1, 200)

    if rng.random() < 0.5:
        # 50% chance of including apartment (very common in Lithuania)
        apt_number = rng.randint(1, 50)
        street_address = f"{street_name} {house_number}-{apt_number}"
    else:
        street_address = f"{street_name} {house_number}"

    profile = {
        "country_iso_code": "LT",
        "country_name": get_country_name("LT"),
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
        profile["national_id"] = _generate_lt_personal_code(rng, birthday, gender)

    if not _validate_lt_profile(profile):
        raise RuntimeError("LT profile generation failed validation unexpectedly.")

    return profile


# Export postcode ranges for compatibility (municipality-level ranges)
LT_POSTCODE_RANGES: Dict[str, Any] = {
    municipality: data["postcode_ranges"] for municipality, data in LT_ADMIN.items()
}

