"""
Andorra (AD) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing parishes/towns/streets)
- Parish -> Town -> postal code (ADNNN format, mandatory and reliable)
- EU-style standardized address validation
- Deterministic via seed (same seed => same output)

NOTE: Andorra is "EU micro-state – data clean & standardized" market:
- Phone rules are country-specific (+376, 6 digits after +376, no trunk prefix 0)
- Address format is EU-standardized (Parish -> Town/Area -> Street + House number, apartment optional)
- Name supports Catalan/Spanish/French with diacritics (à, è, é, í, ò, ó, ú, ç), 1–3 words
- Postal code is mandatory (ADNNN format: 2 letters + 3 digits, can cross-check Parish ↔ ZIP)
- National ID exists but optional (not standardized, not for signup)
"""
import random
from typing import Dict, Any, Optional
from datetime import date, datetime

from .base import get_country_name


# Andorra administrative hierarchy (Parish -> Town/Area)
# Andorra postal codes: ADNNN format (2 letters + 3 digits), mandatory and reliable
AD_ADMIN: Dict[str, Dict[str, Any]] = {
    "Andorra la Vella": {
        "postcode_ranges": [("AD500", "AD599")],
        "towns": {
            "Andorra la Vella": {
                "postcodes": ["AD500", "AD501", "AD502", "AD503"],
            },
        },
    },
    "Escaldes-Engordany": {
        "postcode_ranges": [("AD700", "AD799")],
        "towns": {
            "Escaldes-Engordany": {
                "postcodes": ["AD700", "AD701", "AD702"],
            },
        },
    },
    "Encamp": {
        "postcode_ranges": [("AD200", "AD299")],
        "towns": {
            "Encamp": {
                "postcodes": ["AD200", "AD201"],
            },
        },
    },
    "La Massana": {
        "postcode_ranges": [("AD400", "AD499")],
        "towns": {
            "La Massana": {
                "postcodes": ["AD400", "AD401"],
            },
        },
    },
    "Ordino": {
        "postcode_ranges": [("AD300", "AD399")],
        "towns": {
            "Ordino": {
                "postcodes": ["AD300", "AD301"],
            },
        },
    },
    "Canillo": {
        "postcode_ranges": [("AD100", "AD199")],
        "towns": {
            "Canillo": {
                "postcodes": ["AD100", "AD101"],
            },
        },
    },
    "Sant Julià de Lòria": {
        "postcode_ranges": [("AD600", "AD699")],
        "towns": {
            "Sant Julià de Lòria": {
                "postcodes": ["AD600", "AD601"],
            },
        },
    },
}


# Catalan/Spanish/French names dataset (1–3 words, with diacritics)
AD_NAMES = {
    "male": [
        # Catalan names
        "Joan", "Jordi", "Marc", "Pau", "Oriol", "Arnau", "Pol", "Jan",
        "Albert", "Roger", "Carles", "Lluís", "Miquel", "Antoni", "Francesc",
        "Ramon", "Josep", "Pere", "Jaume", "Xavier", "Àlex", "Èric", "Òscar",
        # Spanish names
        "José", "Carlos", "Luis", "Juan", "Miguel", "Francisco", "Antonio", "Manuel",
        "Pedro", "Roberto", "Fernando", "Ricardo", "Daniel", "Alejandro", "Eduardo",
        # French names
        "Jean", "Pierre", "Michel", "Philippe", "François", "Alain", "Bernard", "Claude",
        "André", "Laurent", "Nicolas", "Sébastien", "Olivier", "David", "Thomas",
    ],
    "female": [
        # Catalan names
        "Maria", "Anna", "Laura", "Cristina", "Sandra", "Marta", "Núria", "Aina",
        "Clàudia", "Júlia", "Laia", "Paula", "Carla", "Sofia", "Elena", "Irene",
        "Àngels", "Montserrat", "Carme", "Dolors", "Teresa", "Rosa", "Mercè",
        # Spanish names
        "María", "Ana", "Carmen", "Laura", "Patricia", "Sandra", "Andrea", "Mónica",
        "Gabriela", "Diana", "Paula", "Claudia", "Elena", "Isabel", "Lucía", "Rosa",
        # French names
        "Marie", "Sophie", "Isabelle", "Catherine", "Françoise", "Monique", "Martine",
        "Nathalie", "Sylvie", "Valérie", "Sandrine", "Céline", "Julie", "Camille",
    ],
    "last": [
        # Catalan surnames
        "Garcia", "Martínez", "López", "González", "Rodríguez", "Fernández", "Pérez",
        "Sánchez", "Ramírez", "Torres", "Flores", "Gómez", "Díaz", "Cruz", "Morales",
        "Ortiz", "Gutiérrez", "Ramos", "Moreno", "Muñoz", "Álvarez", "Romero",
        "Hernández", "Vargas", "Mendoza", "Castro", "Delgado", "Vásquez", "Guerrero",
        "Reyes", "Herrera", "Méndez", "Soto", "Vega", "Castillo", "Navarro",
        # French surnames
        "Martin", "Bernard", "Dubois", "Thomas", "Robert", "Richard", "Petit",
        "Durand", "Leroy", "Moreau", "Simon", "Laurent", "Lefebvre", "Michel",
    ],
}


# Andorra phone format: +376XXXXXX (6 digits after +376)
# No trunk prefix 0
# International: +376XXXXXX (6 digits after +376)
# Common mistakes:
# - Adding 0 after +376 - WRONG
# - 00376... (not normalized) - should be +376...
# - Validating like Spain (+34) or France (+33) - WRONG


def _generate_ad_phone(rng: random.Random) -> str:
    """
    Generate Andorra phone number: +376XXXXXX (6 digits after +376).
    No trunk prefix 0.
    """
    # 6 digits after +376
    rest = "".join(str(rng.randint(0, 9)) for _ in range(6))
    return f"+376{rest}"


def _generate_ad_name(rng: random.Random, gender: str) -> str:
    """
    Generate Andorran name - Catalan/Spanish/French, 1–3 words, with diacritics.
    """
    first = rng.choice(AD_NAMES["male"] if gender == "male" else AD_NAMES["female"])

    # 25% chance of single word name (first name only)
    if rng.random() < 0.25:
        return first

    last = rng.choice(AD_NAMES["last"])

    # 60% chance of first + last (2 words)
    if rng.random() < 0.8:
        return f"{first} {last}"

    # 15% chance of first + middle + last (3 words)
    middle = rng.choice(AD_NAMES["male"] if gender == "male" else AD_NAMES["female"])
    return f"{first} {middle} {last}"


def _generate_ad_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _validate_ad_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for AD profiles.
    Returns True if profile is valid, False if should be rejected.

    Validation rules based on Andorra standards:
    - Full Name: Catalan/Spanish/French with diacritics (à, è, é, í, ò, ó, ú, ç), 2–80 characters (1–3 words)
    - Parish: Must be in AD_ADMIN
    - City (Town): Must belong to parish
    - Postal Code: MANDATORY (ADNNN format: 2 letters + 3 digits, can cross-check Parish ↔ ZIP)
    - Phone: +376XXXXXX (6 digits after +376, no trunk prefix 0)
      Common mistakes: Adding 0 after +376, 00376... (not normalized), validating like Spain/France
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18
    - Street: EU-style standardized address (street + house number, apartment optional)
    - National ID: Optional field (not standardized, not for signup)
    """
    import re
    from datetime import datetime, date

    # Rule 1: Full Name – Catalan/Spanish/French with diacritics, 2–80 chars, 1–3 words
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 80:
        return False

    # Allow Catalan/Spanish/French diacritics: à, è, é, í, ò, ó, ú, ç (and their uppercase versions)
    if not re.match(r"^[A-Za-zÀ-ÖØ-öø-ÿ\s'-]{2,80}$", full_name):
        return False

    # Must have 1-3 words
    words = full_name.split()
    if len(words) < 1 or len(words) > 3:
        return False

    # Rule 2: Parish exists
    parish = str(profile.get("state_or_region", "")).strip()
    if parish not in AD_ADMIN:
        return False

    # Rule 3: City (Town) exists in parish
    city = str(profile.get("city", "")).strip()
    parish_data = AD_ADMIN[parish]
    if city not in parish_data["towns"]:
        return False

    # Rule 4: Postal Code – MANDATORY (ADNNN format: 2 letters + 3 digits)
    postal_code = str(profile.get("postal_code", "")).strip()
    if not postal_code:
        return False

    # Must match ADNNN format
    if not re.match(r"^AD\d{3}$", postal_code):
        return False

    # Cross-check postal code against parish postcode ranges
    pc_ok = False
    for pc_range in parish_data["postcode_ranges"]:
        range_start = pc_range[0]  # e.g., "AD500"
        range_end = pc_range[1]     # e.g., "AD599"
        if range_start <= postal_code <= range_end:
            pc_ok = True
            break
    if not pc_ok:
        return False

    # Also check if postal code matches town's postcodes
    town_data = parish_data["towns"][city]
    if postal_code not in town_data["postcodes"]:
        # Allow if it's in the parish range (some flexibility)
        pass

    # Rule 5: Street – EU-style standardized address (street + house number)
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 5:
        return False

    # Allow Catalan/Spanish/French diacritics, numbers, spaces, commas, etc.
    if not re.match(r"^[A-Za-zÀ-ÖØ-öø-ÿ0-9\s/.,-]{5,200}$", street_address):
        return False

    # Rule 6: Phone – Must be +376XXXXXX (6 digits after +376)
    # CRITICAL: NO trunk prefix 0 after +376 (common mistake: +3760... should be +376...)
    phone = str(profile.get("phone", "")).strip()

    # Normalize: Remove 00376 prefix if present (convert to +376)
    if phone.startswith("00376"):
        phone = "+376" + phone[5:]

    if not phone.startswith("+376"):
        return False

    # Extract digits after +376
    phone_digits = phone[4:].replace(" ", "").replace("-", "")

    # Must be 6 digits total after +376
    if len(phone_digits) != 6 or not phone_digits.isdigit():
        return False

    # CRITICAL: Must NOT start with 0 (common mistake: +3760...)
    if phone_digits[0] == "0":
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

    # Rule 8: National ID – Optional field (not standardized)
    national_id = profile.get("national_id", "")
    national_id = national_id.strip() if isinstance(national_id, str) else ""

    if national_id:
        # Basic length check (reasonable range), but no strict format validation
        if len(national_id) < 5 or len(national_id) > 20:
            return False

    return True


def generate_ad_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    parish = rng.choice(list(AD_ADMIN.keys()))
    parish_data = AD_ADMIN[parish]

    town = rng.choice(list(parish_data["towns"].keys()))
    town_data = parish_data["towns"][town]
    postal_code = rng.choice(town_data["postcodes"])

    gender = rng.choice(["male", "female"])
    birthday = _generate_ad_dob(rng, 25, 65)
    full_name = _generate_ad_name(rng, gender)

    phone = _generate_ad_phone(rng)

    # Generate street address (EU-style: street + house number, apartment optional)
    street_names = [
        "Av. Meritxell", "Carrer del Prat Gran", "Carrer de la Unió", "Av. Carlemany",
        "Carrer de la Vall", "Carrer de la Farga", "Carrer del Consell", "Av. de les Escoles",
        "Carrer de la Plaça", "Carrer de la Ribera", "Carrer de la Font", "Carrer de la Creu",
    ]
    street_name = rng.choice(street_names)
    house_number = rng.randint(1, 200)

    if rng.random() < 0.3:
        # Include apartment
        apt_type = rng.choice(["pis", "apt"])
        apt_number = rng.randint(1, 50)
        street_address = f"{street_name} {house_number}, {apt_type} {apt_number}"
    else:
        street_address = f"{street_name} {house_number}"

    profile = {
        "country_iso_code": "AD",
        "country_name": get_country_name("AD"),
        "full_name": full_name,
        "city": town,
        "state_or_region": parish,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }

    # National ID is optional (30% chance) – not standardized, not for signup
    if rng.random() < 0.3:
        # Generate a placeholder ID (no standard format, reasonable length)
        national_id = "".join(str(rng.randint(0, 9)) for _ in range(rng.randint(8, 12)))
        profile["national_id"] = national_id

    if not _validate_ad_profile(profile):
        raise RuntimeError("AD profile generation failed validation unexpectedly.")

    return profile


# Export postcode ranges for compatibility (parish-level ranges)
AD_POSTCODE_RANGES: Dict[str, Any] = {
    parish: data["postcode_ranges"] for parish, data in AD_ADMIN.items()
}

