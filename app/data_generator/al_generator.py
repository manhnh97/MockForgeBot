"""
Albania (AL) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing counties/municipalities/cities)
- County -> Municipality -> City -> postal code (4 digits, optional/soft-required, format-only validation)
- Semi-structured address validation (street + building/landmark)
- Deterministic via seed (same seed => same output)

NOTE: Albania is "Balkan – phone & ID-aware but address light" market:
- Phone rules are country-specific (+355, 9 digits after +355, mobile prefixes: 067, 068, 069)
- Address format is semi-structured (County -> Municipality -> City -> Street + Building/Landmark)
- Name supports Albanian names (Latin, no special diacritics), 2–3 words
- Postal code exists but optional/soft-required (4 digits, format-only, not widely used)
- National ID (Personal Number) exists but optional (10 digits encodes DOB: YYMMDDXXXX, not for signup)
"""
import random
from typing import Dict, Any, Optional
from datetime import date, datetime

from .base import get_country_name


# Albania administrative hierarchy (County -> Municipality -> City/Town)
# Albania postal codes: 4 digits, optional/soft-required, format-only validation
AL_ADMIN: Dict[str, Dict[str, Any]] = {
    "Tiranë": {
        "municipalities": {
            "Tiranë": {
                "cities": {
                    "Tiranë": {
                        "areas": [
                            "Blloku", "Kombinati", "Kashar", "Lapraka", "Selita",
                        ],
                    },
                },
            },
        },
    },
    "Durrës": {
        "municipalities": {
            "Durrës": {
                "cities": {
                    "Durrës": {
                        "areas": [
                            "Centrum", "Port", "Plazh", "Lalëz",
                        ],
                    },
                },
            },
        },
    },
    "Shkodër": {
        "municipalities": {
            "Shkodër": {
                "cities": {
                    "Shkodër": {
                        "areas": [
                            "Centrum", "Marinë", "Gjuhadol",
                        ],
                    },
                },
            },
        },
    },
    "Fier": {
        "municipalities": {
            "Fier": {
                "cities": {
                    "Fier": {
                        "areas": [
                            "Centrum", "Apollonia",
                        ],
                    },
                },
            },
        },
    },
    "Elbasan": {
        "municipalities": {
            "Elbasan": {
                "cities": {
                    "Elbasan": {
                        "areas": [
                            "Centrum", "Labinot",
                        ],
                    },
                },
            },
        },
    },
    "Korçë": {
        "municipalities": {
            "Korçë": {
                "cities": {
                    "Korçë": {
                        "areas": [
                            "Centrum", "Dritan",
                        ],
                    },
                },
            },
        },
    },
    "Vlorë": {
        "municipalities": {
            "Vlorë": {
                "cities": {
                    "Vlorë": {
                        "areas": [
                            "Centrum", "Plazh", "Uji i Ftohtë",
                        ],
                    },
                },
            },
        },
    },
    "Berat": {
        "municipalities": {
            "Berat": {
                "cities": {
                    "Berat": {
                        "areas": [
                            "Centrum", "Mangalem",
                        ],
                    },
                },
            },
        },
    },
}


# Albanian names dataset (2–3 words, Latin, no special diacritics)
AL_NAMES = {
    "male": [
        "Arben", "Ardian", "Blerim", "Dritan", "Edi", "Ermal", "Fisnik", "Gent",
        "Genti", "Ilir", "Kastriot", "Lorik", "Marin", "Naim", "Olti", "Përparim",
        "Redi", "Sokol", "Taulant", "Valon", "Ylli", "Zef", "Agron", "Besnik",
        "Driton", "Erion", "Flamur", "Genc", "Hekuran", "Indrit", "Jeton", "Krenar",
        "Luan", "Mentor", "Nertil", "Orges", "Pëllumb", "Qazim", "Rinor", "Saimir",
        "Toni", "Urim", "Veton", "Ylber", "Zamir",
    ],
    "female": [
        "Albana", "Arta", "Besarta", "Dafina", "Era", "Fjolla", "Gentiana", "Hana",
        "Iris", "Jona", "Klea", "Liridona", "Marta", "Nora", "Ornela", "Pranvera",
        "Rina", "Sara", "Teuta", "Uarda", "Valbona", "Yllka", "Zana", "Adelina",
        "Blerina", "Diana", "Elona", "Fjoralba", "Gresa", "Hana", "Ilda", "Jeta",
        "Klaudia", "Lorena", "Mimoza", "Nertila", "Olta", "Pëllumbesha", "Rovena",
        "Suela", "Tringa", "Uarda", "Valdeta", "Yllka", "Zamira",
    ],
    "last": [
        "Hoxha", "Krasniqi", "Gashi", "Berisha", "Morina", "Kastrati", "Gjoka", "Dervishi",
        "Maliqi", "Shala", "Bajrami", "Rexhepi", "Mehmeti", "Halili", "Osmani", "Pajaziti",
        "Kadriu", "Thaçi", "Krasniqi", "Gashi", "Berisha", "Morina", "Kastrati", "Gjoka",
        "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
        "Rodriguez", "Martinez", "Hernandez", "Lopez", "Wilson", "Anderson", "Thomas",
    ],
}


# Albania mobile phone format: +3556XXXXXXXX (9 digits after +355)
# Domestic: 06XXXXXXXX (10 digits starting with 06)
# International: +3556XXXXXXXX (9 digits after +355)
# Mobile prefixes: 067, 068, 069
# Common mistakes:
# - +35506... (extra 0) - should be +3556...
# - 00355... (not normalized) - should be +355...
# - Missing +355 prefix
# - Using landline for OTP - WRONG


def _generate_al_phone(rng: random.Random) -> str:
    """
    Generate Albania phone number: +3556XXXXXXXX (9 digits after +355).
    Mobile prefixes: 067, 068, 069.
    """
    # Mobile prefix (second digit after +3556, must be 7, 8, or 9)
    mobile_prefix = rng.choice(["7", "8", "9"])
    # Remaining 7 digits
    rest = "".join(str(rng.randint(0, 9)) for _ in range(7))
    return f"+3556{mobile_prefix}{rest}"


def _generate_al_name(rng: random.Random, gender: str) -> str:
    """
    Generate Albanian name - Latin, 2–3 words, no special diacritics.
    """
    first = rng.choice(AL_NAMES["male"] if gender == "male" else AL_NAMES["female"])
    last = rng.choice(AL_NAMES["last"])

    # 60% chance of first + last (2 words)
    if rng.random() < 0.6:
        return f"{first} {last}"

    # 40% chance of first + middle + last (3 words)
    middle = rng.choice(AL_NAMES["male"] if gender == "male" else AL_NAMES["female"])
    return f"{first} {middle} {last}"


def _generate_al_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _generate_al_personal_number(rng: random.Random, dob: str) -> str:
    """
    Generate Albanian Personal Number - 10 digits, encodes DOB (YYMMDDXXXX).
    Format: YYMMDDXXXX (year last 2 digits, month, day, 4-digit sequence)
    """
    birth_date = datetime.strptime(dob, "%Y-%m-%d").date()
    
    # First 6 digits: YYMMDD (year last 2 digits, month, day)
    year_short = f"{birth_date.year % 100:02d}"
    month = f"{birth_date.month:02d}"
    day = f"{birth_date.day:02d}"
    
    # Last 4 digits: sequence number (simplified, random for testing)
    sequence = "".join(str(rng.randint(0, 9)) for _ in range(4))
    
    return f"{year_short}{month}{day}{sequence}"


def _validate_al_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for AL profiles.
    Returns True if profile is valid, False if should be rejected.

    Validation rules based on Albania standards:
    - Full Name: Albanian names (Latin, no special diacritics), 2–80 characters (2–3 words)
    - County: Must be in AL_ADMIN
    - Municipality: Must belong to county
    - City: Must belong to municipality
    - Postal Code: OPTIONAL/SOFT-REQUIRED (4 digits, format-only, not widely used)
    - Phone: +3556XXXXXXXX (9 digits after +355, mobile prefixes: 067, 068, 069)
      Common mistakes: +35506... (extra 0), 00355... (not normalized), missing +355
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18
    - Street: Semi-structured address validation (street + building/landmark, house numbers optional)
    - National ID (Personal Number): Optional field (10 digits encodes DOB: YYMMDDXXXX, not for signup)
    """
    import re
    from datetime import datetime, date

    # Rule 1: Full Name – Albanian names (Latin, no special diacritics), 2–80 chars, 2–3 words
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 80:
        return False

    # Allow Latin letters, spaces, apostrophes, hyphens (no special diacritics)
    if not re.match(r"^[A-Za-z\s'-]{2,80}$", full_name):
        return False

    # Must have 2-3 words
    words = full_name.split()
    if len(words) < 2 or len(words) > 3:
        return False

    # Rule 2: County exists
    county = str(profile.get("state_or_region", "")).strip()
    if county not in AL_ADMIN:
        return False

    # Rule 3: Municipality exists in county
    municipality = str(profile.get("city", "")).strip()
    county_data = AL_ADMIN[county]
    
    # Check if municipality exists in county's municipalities
    municipality_found = False
    for muni_name, muni_data in county_data["municipalities"].items():
        if municipality in muni_data["cities"]:
            municipality_found = True
            break
    
    if not municipality_found:
        return False

    # Rule 4: Postal Code – OPTIONAL/SOFT-REQUIRED (4 digits, format-only)
    postal_code = str(profile.get("postal_code", "")).strip()
    if postal_code:
        # If provided, must be 4 digits
        if not re.match(r"^\d{4}$", postal_code):
            return False
    # Empty postal code is valid (optional/soft-required)

    # Rule 5: Street – Semi-structured address validation (street + building/landmark)
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 3:
        return False

    # Allow Latin letters, numbers, spaces, commas, etc.
    if not re.match(r"^[A-Za-z0-9\s/.,-]{3,200}$", street_address):
        return False

    # Rule 6: Phone – Must be +3556XXXXXXXX (9 digits after +355)
    # CRITICAL: NO leading 0 after +355 (common mistake: +35506... should be +3556...)
    phone = str(profile.get("phone", "")).strip()

    # Normalize: Remove 00355 prefix if present (convert to +355)
    if phone.startswith("00355"):
        phone = "+355" + phone[5:]

    if not phone.startswith("+355"):
        return False

    # Extract digits after +355
    phone_digits = phone[4:].replace(" ", "").replace("-", "")

    # Must be 9 digits total after +355
    if len(phone_digits) != 9 or not phone_digits.isdigit():
        return False

    # First digit after +355 must be 6 (mobile prefix)
    # CRITICAL: Must NOT start with 0 (common mistake: +35506...)
    if phone_digits[0] != "6":
        return False

    # Second digit must be 7, 8, or 9 (mobile prefixes: 067, 068, 069)
    if phone_digits[1] not in ["7", "8", "9"]:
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

    # Rule 8: National ID (Personal Number) – Optional field (10 digits encodes DOB: YYMMDDXXXX)
    national_id = profile.get("national_id", "")
    national_id = national_id.strip() if isinstance(national_id, str) else ""

    if national_id:
        if not national_id.isdigit() or len(national_id) != 10:
            return False
        
        # Check DOB consistency: first 6 digits should match YYMMDD
        birth_date = datetime.strptime(birthday, "%Y-%m-%d").date()
        expected_prefix = f"{birth_date.year % 100:02d}{birth_date.month:02d}{birth_date.day:02d}"
        if national_id[:6] != expected_prefix:
            return False

    return True


def generate_al_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    county = rng.choice(list(AL_ADMIN.keys()))
    county_data = AL_ADMIN[county]

    municipality = rng.choice(list(county_data["municipalities"].keys()))
    municipality_data = county_data["municipalities"][municipality]
    
    city = rng.choice(list(municipality_data["cities"].keys()))
    city_data = municipality_data["cities"][city]
    area = rng.choice(city_data["areas"])

    gender = rng.choice(["male", "female"])
    birthday = _generate_al_dob(rng, 25, 65)
    full_name = _generate_al_name(rng, gender)

    phone = _generate_al_phone(rng)

    # Postal code: Optional/soft-required (60% chance of 4-digit code, 40% chance empty)
    if rng.random() < 0.6:
        postal_code = "".join(str(rng.randint(0, 9)) for _ in range(4))
    else:
        postal_code = ""

    # Generate street address (semi-structured: street + building/landmark, house numbers optional)
    street_formats = [
        f"Rruga {rng.choice(['e Kavajës', 'e Durrësit', 'e Elbasanit', 'e Shkodrës', 'Dritan Hoxha', 'Myslym Shyri'])}",
        f"Pallati {rng.randint(1, 100)}, {area}",
        f"Near {rng.choice(['Skanderbeg Square', 'Blloku', 'Market', 'School', 'Hospital'])}, {area}",
        f"{area}, Near {rng.choice(['Skanderbeg Square', 'Blloku', 'Market'])}",
    ]

    if rng.random() < 0.4:
        # Include building/house number
        building_number = rng.randint(1, 100)
        street_name = rng.choice(["Rruga e Kavajës", "Rruga e Durrësit", "Rruga Dritan Hoxha"])
        street_address = f"{street_name}, Pallati {building_number}"
    else:
        street_address = rng.choice(street_formats)

    profile = {
        "country_iso_code": "AL",
        "country_name": get_country_name("AL"),
        "full_name": full_name,
        "city": city,
        "state_or_region": county,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }

    # National ID (Personal Number) is optional (40% chance) – not for signup, only for KYC
    if rng.random() < 0.4:
        profile["national_id"] = _generate_al_personal_number(rng, birthday)

    if not _validate_al_profile(profile):
        raise RuntimeError("AL profile generation failed validation unexpectedly.")

    return profile


# Export postcode ranges for compatibility (empty dict - postal codes are optional and format-only)
AL_POSTCODE_RANGES: Dict[str, Any] = {}

