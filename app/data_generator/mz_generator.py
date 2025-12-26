"""
Mozambique (MZ) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing provinces/cities/bairros)
- City/Bairro -> postal code (4 digits, optional, format-only validation)
- Soft street validation (allows bairro + landmark-based address)
- Deterministic via seed (same seed => same output)

NOTE: Mozambique is "Southern Africa – phone-first & bairro-based" market:
- Phone rules are country-specific (+258, 8 digits after +258, mobile prefixes: 82-87)
- Address format is not standardized (bairro-based, landmark-based, house numbers optional)
- Name supports Portuguese with diacritics (á, ã, ç, ê, ô…), 2–4 words
- Postal code exists but is optional (4 digits, format-only, no cross-check)
- National ID (Bilhete de Identidade/BI) exists but optional (9-12 digits, not for signup)
"""
import random
from typing import Dict, Any, Optional
from datetime import date, datetime

from .base import get_country_name


# Mozambique administrative hierarchy (Province -> City/Municipality -> Bairro)
# Mozambique has postal codes (4 digits) but they are optional and not widely used
MZ_ADMIN: Dict[str, Dict[str, Any]] = {
    "Maputo": {
        "cities": {
            "Maputo": {
                "bairros": [
                    "Sommerschield", "Polana", "Coop", "Alto Maé", "Baixa", "Central",
                    "Malhangalene", "Costa do Sol", "Museu", "Maxaquene",
                ],
            },
        },
    },
    "Gaza": {
        "cities": {
            "Xai-Xai": {
                "bairros": [
                    "Centro", "Mangungumete", "Praia", "Mucumbi",
                ],
            },
            "Chókwè": {
                "bairros": [
                    "Centro", "Bairro 25 de Junho", "Bairro Popular",
                ],
            },
        },
    },
    "Inhambane": {
        "cities": {
            "Inhambane": {
                "bairros": [
                    "Centro", "Praia", "Mucumbi", "Tofo",
                ],
            },
            "Maxixe": {
                "bairros": [
                    "Centro", "Bairro Popular", "Praia",
                ],
            },
        },
    },
    "Sofala": {
        "cities": {
            "Beira": {
                "bairros": [
                    "Centro", "Macuti", "Munhava", "Manga", "Matacuane",
                    "Nhangau", "Praia Nova",
                ],
            },
            "Chimoio": {
                "bairros": [
                    "Centro", "Bairro Popular", "Mafambisse",
                ],
            },
        },
    },
    "Manica": {
        "cities": {
            "Chimoio": {
                "bairros": [
                    "Centro", "Bairro Popular", "Mafambisse",
                ],
            },
            "Manica": {
                "bairros": [
                    "Centro", "Bairro Popular",
                ],
            },
        },
    },
    "Tete": {
        "cities": {
            "Tete": {
                "bairros": [
                    "Centro", "Matundo", "Moatize", "Bairro Popular",
                ],
            },
            "Moatize": {
                "bairros": [
                    "Centro", "Bairro Popular",
                ],
            },
        },
    },
    "Zambézia": {
        "cities": {
            "Quelimane": {
                "bairros": [
                    "Centro", "Bairro Popular", "Praia", "Mucumbi",
                ],
            },
            "Mocuba": {
                "bairros": [
                    "Centro", "Bairro Popular",
                ],
            },
        },
    },
    "Nampula": {
        "cities": {
            "Nampula": {
                "bairros": [
                    "Centro", "Bairro Popular", "Mucumbi", "Natite",
                ],
            },
            "Nacala": {
                "bairros": [
                    "Centro", "Bairro Popular", "Praia",
                ],
            },
        },
    },
    "Cabo Delgado": {
        "cities": {
            "Pemba": {
                "bairros": [
                    "Centro", "Bairro Popular", "Praia", "Mucumbi",
                ],
            },
            "Mocímboa da Praia": {
                "bairros": [
                    "Centro", "Bairro Popular",
                ],
            },
        },
    },
    "Niassa": {
        "cities": {
            "Lichinga": {
                "bairros": [
                    "Centro", "Bairro Popular", "Mucumbi",
                ],
            },
            "Cuamba": {
                "bairros": [
                    "Centro", "Bairro Popular",
                ],
            },
        },
    },
}


# Portuguese names dataset (with diacritics, 2–4 words)
MZ_NAMES = {
    "male": [
        "João", "José", "António", "Manuel", "Carlos", "Paulo", "Pedro", "Miguel",
        "Francisco", "Luís", "Fernando", "Ricardo", "Mário", "Eduardo", "Rui",
        "Marcos", "André", "Sérgio", "Nuno", "Bruno", "Daniel", "Rafael",
    ],
    "female": [
        "Maria", "Ana", "Isabel", "Teresa", "Cristina", "Sandra", "Paula", "Carla",
        "Sofia", "Patrícia", "Rita", "Mónica", "Susana", "Helena", "Filipa",
        "Inês", "Joana", "Mariana", "Beatriz", "Carolina", "Diana", "Raquel",
    ],
    "last": [
        "Silva", "Santos", "Ferreira", "Pereira", "Oliveira", "Costa", "Rodrigues",
        "Martins", "Jesus", "Sousa", "Fernandes", "Gonçalves", "Gomes", "Lopes",
        "Marques", "Alves", "Almeida", "Ribeiro", "Pinto", "Carvalho", "Teixeira",
        "Moreira", "Correia", "Mendes", "Nunes", "Soares", "Vieira", "Monteiro",
    ],
}


# Mozambique mobile phone format: +2588XXXXXXXX (8 digits after +258)
# Domestic: 8XXXXXXXX (9 digits starting with 8)
# International: +2588XXXXXXXX (8 digits after +258)
# Mobile prefixes: 82, 83, 84, 85, 86, 87
# Common mistakes:
# - +25808... (extra 0) - should be +2588...
# - 00258... (not normalized) - should be +258...
# - Missing +258 prefix


def _generate_mz_phone(rng: random.Random) -> str:
    """
    Generate Mozambique phone number: +2588XXXXXXXX (8 digits after +258).
    Mobile prefixes: 82, 83, 84, 85, 86, 87.
    """
    # Mobile prefix (second digit after +2588)
    mobile_prefix = rng.choice(["2", "3", "4", "5", "6", "7"])
    # Remaining 6 digits
    rest = "".join(str(rng.randint(0, 9)) for _ in range(6))
    return f"+2588{mobile_prefix}{rest}"


def _generate_mz_name(rng: random.Random, gender: str) -> str:
    """
    Generate Portuguese name - 2–4 words, with Portuguese diacritics.
    """
    first = rng.choice(MZ_NAMES["male"] if gender == "male" else MZ_NAMES["female"])
    last = rng.choice(MZ_NAMES["last"])

    # 60% chance of first + last (2 words)
    if rng.random() < 0.6:
        return f"{first} {last}"

    # 30% chance of first + middle + last (3 words)
    if rng.random() < 0.75:
        middle = rng.choice(MZ_NAMES["male"] if gender == "male" else MZ_NAMES["female"])
        return f"{first} {middle} {last}"

    # 10% chance of first + middle1 + middle2 + last (4 words)
    middle1 = rng.choice(MZ_NAMES["male"] if gender == "male" else MZ_NAMES["female"])
    middle2 = rng.choice(MZ_NAMES["male"] if gender == "male" else MZ_NAMES["female"])
    return f"{first} {middle1} {middle2} {last}"


def _generate_mz_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _generate_mz_bi(rng: random.Random) -> str:
    """
    Generate Bilhete de Identidade (BI) - 9-12 digits.
    Format varies by card generation, so we use a simple numeric format.
    """
    length = rng.choice([9, 10, 11, 12])
    return "".join(str(rng.randint(0, 9)) for _ in range(length))


def _validate_mz_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for MZ profiles.
    Returns True if profile is valid, False if should be rejected.

    Validation rules based on Mozambique standards:
    - Full Name: Portuguese with diacritics (á, ã, ç, ê, ô…), 2–100 characters (2–4 words)
    - Province: Must be in MZ_ADMIN
    - City: Must belong to province
    - Postal Code: OPTIONAL (4 digits, format-only, no cross-check)
    - Phone: +2588XXXXXXXX (8 digits after +258, mobile prefixes: 82-87)
      Common mistakes: +25808... (extra 0), 00258... (not normalized), missing +258
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18
    - Street: Soft validation, allows bairro + landmark-based address
    - National ID (BI): Optional field (9-12 digits, not for signup)
    """
    import re
    from datetime import datetime, date

    # Rule 1: Full Name – Portuguese with diacritics, 2–100 chars, 2–4 words
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 100:
        return False

    # Allow Portuguese diacritics: á, ã, ç, ê, ô, etc.
    if not re.match(r"^[A-Za-zÀ-ÖØ-öø-ÿ\s'-]{2,100}$", full_name):
        return False

    # Must have 2-4 words
    words = full_name.split()
    if len(words) < 2 or len(words) > 4:
        return False

    # Rule 2: Province exists
    province = str(profile.get("state_or_region", "")).strip()
    if province not in MZ_ADMIN:
        return False

    # Rule 3: City exists in province
    city = str(profile.get("city", "")).strip()
    if city not in MZ_ADMIN[province]["cities"]:
        return False

    # Rule 4: Postal Code – OPTIONAL (4 digits, format-only)
    postal_code = str(profile.get("postal_code", "")).strip()
    if postal_code:
        # If provided, must be 4 digits
        if not re.match(r"^\d{4}$", postal_code):
            return False
    # Empty postal code is valid (optional)

    # Rule 5: Street – Soft validation (allows bairro + landmark-based address)
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 3:
        return False

    # Allow Portuguese characters, numbers, spaces, commas, etc.
    if not re.match(r"^[A-Za-zÀ-ÖØ-öø-ÿ0-9\s/.,-]{3,200}$", street_address):
        return False

    # Rule 6: Phone – Must be +2588XXXXXXXX (8 digits after +258)
    # CRITICAL: NO leading 0 after +258 (common mistake: +25808... should be +2588...)
    phone = str(profile.get("phone", "")).strip()

    # Normalize: Remove 00258 prefix if present (convert to +258)
    if phone.startswith("00258"):
        phone = "+258" + phone[5:]

    if not phone.startswith("+258"):
        return False

    # Extract digits after +258
    phone_digits = phone[4:].replace(" ", "").replace("-", "")

    # Must be 8 digits total after +258
    if len(phone_digits) != 8 or not phone_digits.isdigit():
        return False

    # First digit after +258 must be 8 (mobile prefix)
    # CRITICAL: Must NOT start with 0 (common mistake: +25808...)
    if phone_digits[0] != "8":
        return False

    # Second digit must be 2-7 (mobile prefixes: 82, 83, 84, 85, 86, 87)
    if phone_digits[1] not in ["2", "3", "4", "5", "6", "7"]:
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

    # Rule 8: National ID (BI) – Optional field (9-12 digits)
    national_id = profile.get("national_id", "")
    national_id = national_id.strip() if isinstance(national_id, str) else ""

    if national_id:
        if not national_id.isdigit() or not (9 <= len(national_id) <= 12):
            return False

    return True


def generate_mz_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    province = rng.choice(list(MZ_ADMIN.keys()))
    province_data = MZ_ADMIN[province]

    city = rng.choice(list(province_data["cities"].keys()))
    city_data = province_data["cities"][city]
    bairro = rng.choice(city_data["bairros"])

    gender = rng.choice(["male", "female"])
    birthday = _generate_mz_dob(rng, 25, 65)
    full_name = _generate_mz_name(rng, gender)

    phone = _generate_mz_phone(rng)

    # Postal code: Optional (70% chance of empty, 30% chance of 4-digit code)
    if rng.random() < 0.7:
        postal_code = ""
    else:
        postal_code = "".join(str(rng.randint(0, 9)) for _ in range(4))

    # Generate street address (bairro-based, landmark-based, house numbers optional)
    street_formats = [
        f"Bairro {bairro}",
        f"Av. {rng.choice(['Julius Nyerere', 'Mozambique', '25 de Setembro', 'Eduardo Mondlane'])}",
        f"Near {rng.choice(['Mercado Central', 'Praça', 'Escola', 'Hospital'])}",
        f"Rua {rng.choice(['da República', 'da Liberdade', 'da Independência'])}",
    ]

    if rng.random() < 0.3:
        # Include house number
        house_number = rng.randint(1, 500)
        street_address = f"{rng.choice(street_formats)}, {house_number}"
    else:
        street_address = rng.choice(street_formats)

    profile = {
        "country_iso_code": "MZ",
        "country_name": get_country_name("MZ"),
        "full_name": full_name,
        "city": city,
        "state_or_region": province,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }

    # National ID (BI) is optional (40% chance) – not for signup, only for KYC
    if rng.random() < 0.4:
        profile["national_id"] = _generate_mz_bi(rng)

    if not _validate_mz_profile(profile):
        raise RuntimeError("MZ profile generation failed validation unexpectedly.")

    return profile


# Export postcode ranges for compatibility (empty dict - postal codes are optional and not cross-checked)
MZ_POSTCODE_RANGES: Dict[str, Any] = {}
