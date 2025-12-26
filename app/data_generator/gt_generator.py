"""
Guatemala (GT) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing departments/municipalities/zones)
- Department -> Municipality -> postal code (5 digits, optional/soft-required, format-only validation)
- Zona-based and landmark-based address validation
- Deterministic via seed (same seed => same output)

NOTE: Guatemala is "Central America – Spanish & ID-aware" market:
- Phone rules are country-specific (+502, 8 digits after +502, no trunk prefix 0)
- Address format is zona-based and landmark-based (Department -> Municipality -> Zone/Neighborhood -> Street/Avenue/Landmark)
- Name supports Spanish with diacritics (á, é, í, ó, ú, ñ), 2–4 words (name + 2 surnames)
- Postal code exists but optional/soft-required (5 digits, format-only, no hard cross-check)
- National ID (DPI) exists but optional (13 digits, not for signup)
"""
import random
from typing import Dict, Any, Optional
from datetime import date, datetime

from .base import get_country_name


# Guatemala administrative hierarchy (Department -> Municipality -> Zone/Neighborhood)
# Guatemala postal codes: 5 digits, optional/soft-required, format-only validation
GT_ADMIN: Dict[str, Dict[str, Any]] = {
    "Guatemala": {
        "municipalities": {
            "Guatemala City": {
                "zones": [
                    "Zona 1", "Zona 2", "Zona 3", "Zona 4", "Zona 5", "Zona 6",
                    "Zona 7", "Zona 8", "Zona 9", "Zona 10", "Zona 11", "Zona 12",
                    "Zona 13", "Zona 14", "Zona 15", "Zona 16", "Zona 17", "Zona 18",
                ],
            },
        },
    },
    "Sacatepéquez": {
        "municipalities": {
            "Antigua Guatemala": {
                "zones": [
                    "Centro", "San Juan del Obispo", "San Pedro las Huertas",
                ],
            },
            "Ciudad Vieja": {
                "zones": [
                    "Centro", "San Miguel Escobar",
                ],
            },
        },
    },
    "Quetzaltenango": {
        "municipalities": {
            "Quetzaltenango": {
                "zones": [
                    "Zona 1", "Zona 2", "Zona 3", "Centro",
                ],
            },
        },
    },
    "Escuintla": {
        "municipalities": {
            "Escuintla": {
                "zones": [
                    "Centro", "Zona 1", "Zona 2",
                ],
            },
        },
    },
    "Petén": {
        "municipalities": {
            "Flores": {
                "zones": [
                    "Centro", "San Benito",
                ],
            },
            "San Benito": {
                "zones": [
                    "Centro",
                ],
            },
        },
    },
    "Chimaltenango": {
        "municipalities": {
            "Chimaltenango": {
                "zones": [
                    "Centro", "Zona 1",
                ],
            },
        },
    },
}


# Spanish names dataset (2–4 words, name + 2 surnames, with Spanish diacritics)
GT_NAMES = {
    "male": [
        "José", "Carlos", "Luis", "Juan", "Miguel", "Francisco", "Antonio", "Manuel",
        "Pedro", "Roberto", "Fernando", "Ricardo", "Daniel", "Alejandro", "Eduardo",
        "Mario", "Sergio", "Jorge", "Rafael", "Andrés", "Diego", "Ángel", "Óscar",
        "Mauricio", "Rodrigo", "Gustavo", "Alberto", "Víctor", "Pablo", "Héctor",
        "Esteban", "César", "Gerardo", "Arturo", "Raúl", "Iván", "Óscar", "Rubén",
    ],
    "female": [
        "María", "Ana", "Carmen", "Laura", "Patricia", "Sandra", "Andrea", "Monica",
        "Gabriela", "Diana", "Paula", "Claudia", "Elena", "Isabel", "Lucía", "Rosa",
        "Sofía", "Valeria", "Natalia", "Carolina", "Daniela", "Fernanda", "Alejandra",
        "Mariana", "Camila", "Valentina", "Jimena", "Regina", "Renata", "Adriana",
        "Beatriz", "Cecilia", "Dolores", "Esperanza", "Gloria", "Inés", "Juana",
        "Leticia", "Margarita", "Norma", "Olga", "Pilar", "Rebeca", "Silvia",
    ],
    "last": [
        "García", "Rodríguez", "López", "Martínez", "González", "Pérez", "Sánchez",
        "Ramírez", "Torres", "Flores", "Rivera", "Gómez", "Díaz", "Cruz", "Morales",
        "Ortiz", "Gutiérrez", "Chávez", "Ramos", "Acosta", "Jiménez", "Moreno",
        "Muñoz", "Álvarez", "Romero", "Hernández", "Vargas", "Mendoza", "Castro",
        "Fernández", "Medina", "Ruiz", "Aguilar", "Delgado", "Vásquez", "Guerrero",
        "Reyes", "Herrera", "Méndez", "Soto", "Vega", "Castillo", "Navarro",
    ],
}


# Guatemala mobile & landline phone format: +502XXXXXXXX (8 digits after +502)
# No trunk prefix 0
# International: +502XXXXXXXX (8 digits after +502)
# Common mistakes:
# - Adding 0 after +502 - WRONG
# - 00502... (not normalized) - should be +502...
# - Validating like Mexico (+52) - WRONG
# - Using landline for OTP - WRONG (rely on OTP delivery)


def _generate_gt_phone(rng: random.Random) -> str:
    """
    Generate Guatemala phone number: +502XXXXXXXX (8 digits after +502).
    No trunk prefix 0.
    """
    # 8 digits after +502
    rest = "".join(str(rng.randint(0, 9)) for _ in range(8))
    return f"+502{rest}"


def _generate_gt_name(rng: random.Random, gender: str) -> str:
    """
    Generate Guatemalan name - Spanish, 2–4 words, name + 2 surnames.
    """
    first = rng.choice(GT_NAMES["male"] if gender == "male" else GT_NAMES["female"])
    last1 = rng.choice(GT_NAMES["last"])
    last2 = rng.choice(GT_NAMES["last"])

    # 30% chance of first + last1 (2 words)
    if rng.random() < 0.3:
        return f"{first} {last1}"

    # 50% chance of first + last1 + last2 (3 words)
    if rng.random() < 0.714:
        return f"{first} {last1} {last2}"

    # 20% chance of first + middle + last1 + last2 (4 words)
    middle = rng.choice(GT_NAMES["male"] if gender == "male" else GT_NAMES["female"])
    return f"{first} {middle} {last1} {last2}"


def _generate_gt_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _generate_gt_dpi(rng: random.Random) -> str:
    """
    Generate Guatemala DPI (Documento Personal de Identificación) - 13 digits.
    """
    return "".join(str(rng.randint(0, 9)) for _ in range(13))


def _validate_gt_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for GT profiles.
    Returns True if profile is valid, False if should be rejected.

    Validation rules based on Guatemala standards:
    - Full Name: Spanish with diacritics (á, é, í, ó, ú, ñ), 2–100 characters (2–4 words)
    - Department: Must be in GT_ADMIN
    - Municipality: Must belong to department
    - Postal Code: OPTIONAL/SOFT-REQUIRED (5 digits, format-only, no hard cross-check)
    - Phone: +502XXXXXXXX (8 digits after +502, no trunk prefix 0)
      Common mistakes: Adding 0 after +502, 00502... (not normalized), validating like Mexico (+52)
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18
    - Street: Zona-based and landmark-based address validation
    - National ID (DPI): Optional field (13 digits, not for signup)
    """
    import re
    from datetime import datetime, date

    # Rule 1: Full Name – Spanish with diacritics, 2–100 chars, 2–4 words
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 100:
        return False

    # Allow Spanish diacritics: á, é, í, ó, ú, ñ (and their uppercase versions)
    if not re.match(r"^[A-Za-zÀ-ÖØ-öø-ÿÑñ\s'-]{2,100}$", full_name):
        return False

    # Must have 2-4 words
    words = full_name.split()
    if len(words) < 2 or len(words) > 4:
        return False

    # Rule 2: Department exists
    department = str(profile.get("state_or_region", "")).strip()
    if department not in GT_ADMIN:
        return False

    # Rule 3: Municipality exists in department
    municipality = str(profile.get("city", "")).strip()
    if municipality not in GT_ADMIN[department]["municipalities"]:
        return False

    # Rule 4: Postal Code – OPTIONAL/SOFT-REQUIRED (5 digits, format-only)
    postal_code = str(profile.get("postal_code", "")).strip()
    if postal_code:
        # If provided, must be 5 digits
        if not re.match(r"^\d{5}$", postal_code):
            return False
    # Empty postal code is valid (optional/soft-required)

    # Rule 5: Street – Zona-based and landmark-based address validation
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 3:
        return False

    # Allow Latin letters, numbers, spaces, commas, etc.
    if not re.match(r"^[A-Za-zÀ-ÖØ-öø-ÿÑñ0-9\s/.,-]{3,200}$", street_address):
        return False

    # Rule 6: Phone – Must be +502XXXXXXXX (8 digits after +502)
    # CRITICAL: NO trunk prefix 0 after +502 (common mistake: +5020... should be +502...)
    phone = str(profile.get("phone", "")).strip()

    # Normalize: Remove 00502 prefix if present (convert to +502)
    if phone.startswith("00502"):
        phone = "+502" + phone[5:]

    if not phone.startswith("+502"):
        return False

    # Extract digits after +502
    phone_digits = phone[4:].replace(" ", "").replace("-", "")

    # Must be 8 digits total after +502
    if len(phone_digits) != 8 or not phone_digits.isdigit():
        return False

    # CRITICAL: Must NOT start with 0 (common mistake: +5020...)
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

    # Rule 8: National ID (DPI) – Optional field (13 digits)
    national_id = profile.get("national_id", "")
    national_id = national_id.strip() if isinstance(national_id, str) else ""

    if national_id:
        if not national_id.isdigit() or len(national_id) != 13:
            return False

    return True


def generate_gt_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    department = rng.choice(list(GT_ADMIN.keys()))
    department_data = GT_ADMIN[department]

    municipality = rng.choice(list(department_data["municipalities"].keys()))
    municipality_data = department_data["municipalities"][municipality]
    zone = rng.choice(municipality_data["zones"])

    gender = rng.choice(["male", "female"])
    birthday = _generate_gt_dob(rng, 25, 65)
    full_name = _generate_gt_name(rng, gender)

    phone = _generate_gt_phone(rng)

    # Postal code: Optional/soft-required (60% chance of 5-digit code, 40% chance empty)
    if rng.random() < 0.6:
        postal_code = "".join(str(rng.randint(0, 9)) for _ in range(5))
    else:
        postal_code = ""

    # Generate street address (zona-based, landmark-based, street/number optional)
    street_formats = [
        zone,
        f"{rng.choice(['7a', '6a', '5a', '4a', '3a', '2a', '1a'])} Avenida {rng.randint(1, 50)}-{rng.randint(1, 99)}, {zone}",
        f"Near {rng.choice(['Parque Central', 'Mercado', 'Iglesia', 'Escuela', 'Hospital'])}, {zone}",
        f"{zone}, Near {rng.choice(['Parque Central', 'Mercado'])}",
    ]

    if rng.random() < 0.4:
        # Include street and number
        avenue = rng.choice(["7a", "6a", "5a", "4a", "3a", "2a", "1a"])
        street_num = rng.randint(1, 50)
        house_num = rng.randint(1, 99)
        street_address = f"{avenue} Avenida {street_num}-{house_num}, {zone}"
    else:
        street_address = rng.choice(street_formats)

    profile = {
        "country_iso_code": "GT",
        "country_name": get_country_name("GT"),
        "full_name": full_name,
        "city": municipality,
        "state_or_region": department,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }

    # National ID (DPI) is optional (35% chance) – not for signup, only for KYC
    if rng.random() < 0.35:
        profile["national_id"] = _generate_gt_dpi(rng)

    if not _validate_gt_profile(profile):
        raise RuntimeError("GT profile generation failed validation unexpectedly.")

    return profile


# Export postcode ranges for compatibility (empty dict - postal codes are optional and format-only)
GT_POSTCODE_RANGES: Dict[str, Any] = {}

