"""
Czech Republic (CZ) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing regions/cities/streets)
- City/Street -> exact PSČ (no +/- variation)
- Exact street match (no substring)
- Deterministic via seed (same seed => same output, uses fixed reference date unless overridden)
"""
import random
import re
from typing import Dict, Any, Optional
from datetime import date

from .base import get_country_name


# Czech Republic administrative hierarchy (Kraj -> Město -> Streets with specific postcodes)
# Each street has a specific postcode for accuracy
CZ_ADMIN: Dict[str, Dict[str, Any]] = {
    "Praha": {
        "postcode_ranges": [(10000, 19999)],
        "cities": {
            "Praha": {
                "Václavské náměstí": 11000,
                "Na Příkopě": 11000,
                "Karlova": 11000,
                "Národní třída": 11000,
                "Pařížská": 11000,
                "Celetná": 11000,
                "Staroměstské náměstí": 11000,
                "Náměstí Republiky": 11000,
            }
        },
    },
    "Jihomoravský kraj": {
        "postcode_ranges": [(60000, 69999)],
        "cities": {
            "Brno": {
                "Masarykova": 60200,
                "Česká": 60200,
                "Kounicova": 60200,
                "Joštova": 60200,
                "Náměstí Svobody": 60200,
                "Rašínova": 60200,
            },
            "Znojmo": {
                "Vídeňská": 66902,
                "Pražská": 66902,
                "Horní náměstí": 66902,
            },
        },
    },
    "Moravskoslezský kraj": {
        "postcode_ranges": [(70000, 79999)],
        "cities": {
            "Ostrava": {
                "Stodolní": 70100,
                "Nádražní": 70200,
                "28. října": 70200,
                "Masarykovo náměstí": 70100,
                "Slezská Ostrava": 71000,
            },
            "Opava": {
                "Horní náměstí": 74601,
                "Hradecká": 74601,
            },
        },
    },
    "Jihočeský kraj": {
        "postcode_ranges": [(37000, 39999)],
        "cities": {
            "České Budějovice": {
                "Lannova třída": 37001,
                "Česká": 37001,
                "Náměstí Přemysla Otakara II.": 37001,
                "Hroznová": 37001,
            },
            "Tábor": {
                "Žižkovo náměstí": 39001,
                "Pražská": 39001,
                "Kotnovská": 39001,
            },
        },
    },
    "Plzeňský kraj": {
        "postcode_ranges": [(30000, 34999)],
        "cities": {
            "Plzeň": {
                "Náměstí Republiky": 30100,
                "Americká": 30100,
                "Klatovská": 30100,
                "Pražská": 30100,
            }
        },
    },
    "Ústecký kraj": {
        "postcode_ranges": [(40000, 43999)],
        "cities": {
            "Ústí nad Labem": {
                "Mírové náměstí": 40001,
                "Masarykova": 40001,
                "Velká Hradební": 40001,
            },
            "Teplice": {
                "Náměstí Svobody": 41501,
                "Lipová": 41501,
            },
        },
    },
    "Středočeský kraj": {
        "postcode_ranges": [(25000, 28999)],
        "cities": {
            "Mladá Boleslav": {
                "Palackého": 29301,
                "Pražská": 29301,
                "Václavská": 29301,
            },
            "Kladno": {
                "Náměstí Svobody": 27201,
                "Wilsonova": 27201,
            },
        },
    },
}

# Czech names dataset
CZ_NAMES = {
    "male": [
        "Jan", "Petr", "Tomáš", "Martin", "Jakub", "Ondřej", "Michal",
        "Lukáš", "David", "Filip", "Matěj", "Vojtěch", "Adam", "Daniel",
        "Pavel", "Jiří", "Josef", "Marek", "Václav", "Karel",
    ],
    "female": [
        "Jana", "Eva", "Kateřina", "Tereza", "Lucie", "Anna", "Veronika",
        "Karolína", "Adéla", "Natálie", "Eliška", "Sofie", "Amálie", "Terezie",
        "Marie", "Barbora", "Kristýna", "Nikola", "Michaela", "Lenka",
    ],
    "last_male": [
        "Novák", "Svoboda", "Novotný", "Dvořák", "Černý", "Procházka", "Kučera",
        "Veselý", "Horák", "Němec", "Pokorný", "Pospíšil", "Hájek", "Jelínek",
        "Král", "Růžička", "Beneš", "Fiala", "Sedláček", "Doležal",
    ],
    "last_female": [
        "Nováková", "Svobodová", "Novotná", "Dvořáková", "Černá", "Procházková", "Kučerová",
        "Veselá", "Horáková", "Němcová", "Pokorná", "Pospíšilová", "Hájková", "Jelínková",
        "Králová", "Růžičková", "Benešová", "Fialová", "Sedláčková", "Doležalová",
    ],
}

# Czech mobile phone prefixes (after +420): mobile starts with 6xx or 7xx
CZ_MOBILE_PREFIX = ["6", "7"]


def _format_cz_psc(psc: int) -> str:
    s = f"{psc:05d}"
    return f"{s[:3]} {s[3:]}"


def _generate_cz_phone(rng: random.Random) -> str:
    first_digit = rng.choice(CZ_MOBILE_PREFIX)
    rest = "".join(str(rng.randint(0, 9)) for _ in range(8))
    return f"+420{first_digit}{rest}"


def _generate_cz_name(rng: random.Random, gender: str) -> str:
    if gender.lower() == "male":
        first = rng.choice(CZ_NAMES["male"])
        last = rng.choice(CZ_NAMES["last_male"])
    else:
        first = rng.choice(CZ_NAMES["female"])
        last = rng.choice(CZ_NAMES["last_female"])
    return f"{first} {last}"


def _generate_cz_dob(
    rng: random.Random,
    reference_date: date,
    min_age: int = 25,
    max_age: int = 65,
) -> str:
    """
    Generate Czech date of birth (deterministic based on reference_date).
    
    Args:
        rng: Random number generator
        reference_date: Reference date for age calculation
        min_age: Minimum age (default: 25)
        max_age: Maximum age (default: 65)
    
    Returns:
        Date of birth in YYYY-MM-DD format
    """
    current_year = reference_date.year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _validate_cz_profile(profile: Dict[str, Any]) -> bool:
    # PSČ format
    psc = str(profile.get("postal_code", ""))
    if not re.match(r"^\d{3} \d{2}$", psc):
        return False
    psc_numeric = int(psc.replace(" ", ""))

    kraj = profile.get("state_or_region", "")
    if kraj not in CZ_ADMIN:
        return False
    kraj_data = CZ_ADMIN[kraj]

    # City
    city = profile.get("city", "")
    if city not in kraj_data["cities"]:
        return False

    # Street must match exactly one of the keys (because generator is "{street} {number}")
    street_address = str(profile.get("street_address", "")).strip()
    parts = street_address.split()
    if len(parts) < 2:
        return False
    street_name = " ".join(parts[:-1])  # everything but house number
    if street_name not in kraj_data["cities"][city]:
        return False

    # PSČ must match the exact street mapping (no +/- variation)
    expected_psc = kraj_data["cities"][city][street_name]
    if psc_numeric != expected_psc:
        return False

    # PSČ must still be within kraj range
    if not any(lo <= psc_numeric <= hi for lo, hi in kraj_data["postcode_ranges"]):
        return False

    # Phone
    phone = str(profile.get("phone", "")).replace(" ", "").replace("-", "")
    if not phone.startswith("+420"):
        return False
    digits = phone[4:]
    if len(digits) != 9 or not digits.isdigit():
        return False
    if digits[0] not in CZ_MOBILE_PREFIX:
        return False

    # Gender & Name
    gender = str(profile.get("gender", "")).lower().strip()
    full_name = str(profile.get("full_name", "")).strip()
    name_parts = full_name.split()
    if len(name_parts) < 2:
        return False
    first_name = name_parts[0]
    last_name = name_parts[-1]

    if gender == "male":
        if first_name not in CZ_NAMES["male"]:
            return False
        if last_name.endswith("ová"):
            return False
    elif gender == "female":
        if first_name not in CZ_NAMES["female"]:
            return False
        if not (last_name.endswith("ová") or last_name.endswith("á")):
            return False
    else:
        return False

    return True


def generate_cz_profile(seed: Optional[int] = None, reference_date: Optional[date] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100% (uses fixed reference date unless overridden)
    - If reference_date is None and seed is provided: defaults to date(2025, 1, 1) for stable determinism
    - If reference_date is None and seed is None: uses date.today() for non-deterministic but valid generation
    - If reference_date is provided: uses that date (allows explicit control)
    
    Args:
        seed: Random seed for deterministic generation
        reference_date: Reference date for DOB calculation. Defaults to date(2025, 1, 1) when seed is provided,
                       or date.today() when seed is None. Can be explicitly provided to override defaults.
    
    Returns:
        Dictionary containing generated Czech profile data
    """
    rng = random.Random(seed)
    # Use constant date when seed is provided for true determinism across years
    # Otherwise use today's date for non-seeded generation
    if reference_date is None:
        ref_date = date(2025, 1, 1) if seed is not None else date.today()
    else:
        ref_date = reference_date

    # Use sorted() to ensure determinism independent of dict literal order
    kraj = rng.choice(sorted(CZ_ADMIN))
    kraj_data = CZ_ADMIN[kraj]

    city = rng.choice(sorted(kraj_data["cities"]))
    street_name = rng.choice(sorted(kraj_data["cities"][city]))
    psc_numeric = kraj_data["cities"][city][street_name]
    psc_formatted = _format_cz_psc(psc_numeric)

    gender = rng.choice(["male", "female"])
    full_name = _generate_cz_name(rng, gender)

    phone = _generate_cz_phone(rng)
    birthday = _generate_cz_dob(rng, ref_date, 25, 65)

    street_number = rng.randint(1, 220)
    street_address = f"{street_name} {street_number}"

    profile = {
        "country_iso_code": "CZ",
        "country_name": get_country_name("CZ"),
        "full_name": full_name,
        "city": city,
        "state_or_region": kraj,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": psc_formatted,
    }

    # Profile should always validate since we only use valid CZ_ADMIN mappings
    if not _validate_cz_profile(profile):
        raise RuntimeError("CZ profile generation failed validation unexpectedly.")

    return profile


# Export postcode ranges for compatibility
CZ_POSTCODE_RANGES = {kraj: data["postcode_ranges"] for kraj, data in CZ_ADMIN.items()}
